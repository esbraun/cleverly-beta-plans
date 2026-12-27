import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from h import *
from joblib import Parallel, delayed
from scipy import stats
FLAT=True
def record(contr):
    """rule A loading, silent share s, events e; entries sit in the node piece where the outcome shows"""
    R=rules(); D=R['D']; obs,F,val=R['obs'],R['F'],R['val']
    data,model,fits=CAP['a']; inv=R['inv']; n,C,p=D.shape; wt=np.asarray(data.weights)
    hor=np.array([c.horizon for c in model.cells]); nT=hor.max(); A=np.atleast_2d(contr)
    sc=np.linalg.norm(D[obs],axis=0); N=L._null_space((D[obs]/sc)[~F[obs]]) if F.any() else np.zeros((p,0))
    # node at which each (row,cell) shows its outcome
    where=np.zeros((n,C),int)
    for k,fi in enumerate(fits):
        for node in fi.scored_nodes:
            m=node.trained_on&(node.clever!=0)
            if node.time<fi.horizon: m=m&(data.event_by(node.time)>0) if data.is_survival else m&False
            where[m,k]=node.time
    out=[]
    for a in A:
        tot=keep=0.; evs=[]; per=np.zeros(n)
        for t,pc in enumerate(R['pieces']):
            r=np.arange(L._shape(pc)[0]); s,root,pull,des=L._piece_block(pc,r); g=(inv@pc.loading).T@a
            if t<nT:
                live=[k for k in range(C) if hor[k]>=t+1]
                h=(L._take(pc.score,r)[:,:,None]*L._take(pc.design,r))@g
                cov=M.pooled_covariance(L._take(pc.residual,r),(L._take(pc.score,r)!=0).astype(float),wt) if FLAT else pc.covariance
                S=cov.matrix; sp=1. if cov.spread is None else cov.spread
                hs=h*sp; ti=np.einsum('ij,jk,ik->i',hs,S,hs); m=np.zeros_like(hs,bool)
                for q,k in enumerate(live): m[:,q]=F[:,k]&(where[:,k]==t+1)&obs[:,k]
                rd=[q for q,k in enumerate(live) if data.is_survival or hor[k]==t+1]
                if not rd: tot+=ti.sum(); keep+=ti.sum(); per+=ti; continue
                v1=np.einsum('ij,jk,ik->i',hs[:,rd],S[np.ix_(rd,rd)],hs[:,rd])
                y1=data.event_by(t+1,fits[0].cause) if data.is_survival else np.asarray(data.outcome_at(t+1) if True else 0,float)
                evs.append((v1[v1>0],np.asarray(y1,float)[v1>0]))
                h2=np.where(m,0,hs); keep+=np.einsum('ij,jk,ik->i',h2,S,h2).sum(); tot+=ti.sum(); per+=ti
            else:
                x=((root@g)**2).sum(1); tot+=x.sum(); keep+=x.sum(); per+=x
        def ev():
            vals=np.unique(np.concatenate([y for _,y in evs])); best=np.inf
            for y in (vals if len(vals)<=30 else []):
                e=sum((v[q!=y].sum()*v.sum()/(v**2).sum()) for v,q in evs if len(v)); best=min(best,e)
            if len(vals)>30:
                c=pd.Series(np.concatenate([y for _,y in evs])).value_counts().index[:3]
                best=min(sum((v[q!=y].sum()*v.sum()/(v**2).sum()) for v,q in evs if len(v)) for y in c)
            return best
        w=np.linalg.norm(a@N) if N.shape[1] else 0.
        out.append((w>1e-8,max(0,1-keep/tot),ev(),1/np.sum((per/tot)**2)))
    return out
def final(contr,IC):
    """the plan's rule: entries from the cells' steps; s = hidden/(reported+hidden)"""
    data,model,fits=CAP['a']; jac=CAP['p'][1]; n,C,p=model.design.shape; w=np.asarray(data.weights)
    obs,val=M.cell_outcomes(data,fits); obs=obs&(w[:,None]*model.weights>0)
    D=model.design[obs]; F=np.zeros_like(obs); F[obs]=one_value_rows(D,np.ones(len(D)),val[obs])
    scale=np.ptp(np.asarray(data.outcome_at(fits[0].horizon),float)[obs.any(1)]) if False else 1.
    out=[]; G=np.linalg.inv(jac).T
    for a in np.atleast_2d(contr):
        g=G@a; evs=[]; hid=0.; T=max(f.horizon for f in fits)
        for t in range(1,T+1):
            eta=np.zeros(n); fe=np.zeros(n); r2=[];y=np.full(n,np.nan)
            for k,f in enumerate(fits):
                if f.horizon<t or (not data.is_survival and f.horizon!=t): continue
                nd=[q for q in f.scored_nodes if q.time==t]
                if not nd: continue
                nd=nd[0]; m=nd.trained_on&(nd.clever!=0)&(model.weights[:,k]>0)
                z=w*model.weights[:,k]*nd.clever*(model.design[:,k]@g)*m
                eta+=z
                sh=(data.event_by(t)>0)|(f.horizon==t) if data.is_survival else np.ones(n,bool)
                fe+=z*(F[:,k]&sh)
                yy=np.asarray(data.event_by(t,f.cause) if data.is_survival else data.outcome_at(t),float); y[m]=yy[m]
                r2.append(SC*(f.steps[t-1].pseudo_outcome-f.steps[t-1].targeted)[m])
            if not r2: continue
            s2=np.mean(np.concatenate(r2)**2); v=eta**2; hid+=s2*(fe**2).sum(); evs.append((v[v>0],y[v>0]))
        rep=((IC@a)**2).sum()
        vals=np.unique(np.concatenate([q for _,q in evs]))
        if len(vals)>30: vals=pd.Series(np.concatenate([q for _,q in evs])).value_counts().index[:3]
        e=min(sum(v[q!=u].sum()*v.sum()/(v**2).sum() for v,q in evs) for u in vals)
        out.append((hid/(hid+rep) if hid+rep>0 else 1.,e))
    return out
SC=1.
SDRMODE=False
def fit(f,cols,terms,link='identity',mods=('V','X'),q=(0,2),n_folds=1,regs=None,learner=None,**k):
    d=LongitudinalData.from_frame(f,outcome='Y',treatment=['A','A2'],baseline=list(mods),time_varying=[[],[]])
    def des(label,h,data):
        dose={'never':0.,'always':1.}[next(t for t in('never','always') if t in str(label))]
        return np.column_stack(cols(dose,{m:np.asarray(data[m],float) for m in mods}))
    m=MSM(design=des,terms=terms,design_kind='known',link=link)
    lr=learner or LinearRegression
    return LTMLE({'never':0,'always':1},outcome_learner=lr(),pseudo_learner=lr(),treatment_learner=LogisticRegression(),n_folds=n_folds,random_state=0,simultaneous=False,msm=m,**({"q_bounds":q} if q else {}),**k).fit(d)
def summ(res,contr,truth):
    names=list(res.estimates); est=np.array([res.estimates[k].psi for k in names])
    es=[res.estimates[k] for k in names]
    IC=np.column_stack([np.asarray(e.influence_curve) for e in es])
    rec=record(contr) if not SDRMODE else None; fin=final(contr,IC); n=len(IC); out=[]
    if rec is None: rec=[(False,x[0],x[1],0) for x in fin]
    for a,t,(A,s,e,nr),(s2,e2) in zip(np.atleast_2d(contr),truth,rec,fin):
        # shipped status of this combination through its deciding design
        from cleverly.inference._projection_leverage import DecidingCombination
        dc=DecidingCombination(es[0].deciding[0].design,np.asarray(a,float)); df=dc.deciding_df
        se=np.sqrt(np.sum((IC@a)**2)/n**2); v=est@a
        crit=stats.t.ppf(.975,df) if 0<df<39 else 1.96
        out.append(dict(shown=df>=2,A=A,s=s,e=e,rows=nr,s2=s2,e2=e2,se=se,est=v,truth=t,cov=abs(v-t)<=crit*se))
    return out
