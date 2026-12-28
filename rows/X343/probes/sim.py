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
        rep=REP(IC@a)
        vals=np.unique(np.concatenate([q for _,q in evs]))
        if len(vals)>30: vals=pd.Series(np.concatenate([q for _,q in evs])).value_counts().index[:3]
        e=min(sum(v[q!=u].sum()*v.sum()/(v**2).sum() for v,q in evs) for u in vals)
        out.append((hid/(hid+rep) if hid+rep>0 else 1.,e))
    return out
SC=1.
CL=None
def REP(c): return (c**2).sum() if CL is None else (np.bincount(CL,c)**2).sum()
SDRMODE=False
def fit(f,cols,terms,link='identity',mods=('V','X'),q=(0,2),n_folds=1,regs=None,learner=None,**k):
    d=LongitudinalData.from_frame(f,outcome='Y',treatment=['A','A2'],baseline=list(mods),time_varying=[[],['L']] if 'L' in f else [[],[]],**({'weights':'WT'} if 'WT' in f else {}),**({'id':'ID'} if 'ID' in f else {}))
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
        se=np.sqrt(REP(IC@a)/n**2); v=est@a
        crit=stats.t.ppf(.975,df) if 0<df<39 else 1.96
        out.append(dict(shown=df>=2,A=A,s=s,e=e,rows=nr,s2=s2,e2=e2,se=se,est=v,truth=t,cov=abs(v-t)<=crit*se))
    return out
CUTS=(.8,.9)
ATOM=True
def leading(l,y,c,sides=True):
    """entries of a one-valued leading set, by side of the loading"""
    out=np.zeros(len(l),bool)
    top=np.abs(l).max(initial=0)
    for sg in ((1,-1) if sides else (0,)):
        ix=np.flatnonzero((l*sg>1e-9*top) if sg else (np.abs(l)>1e-9*top))
        if not len(ix): continue
        o=ix[np.argsort(-np.abs(l[ix]),kind='stable')]; q=l[o]**2; cs=np.cumsum(q)
        m=np.searchsorted(cs,c*cs[-1]*(1-1e-12)); m=min(m,len(o)-1)
        G=ix[np.abs(l[ix])>=abs(l[o[m]])*(1-1e-9)]
        if np.ptp(y[G])<=1e-14*max(1,np.abs(y).max()) and (not ATOM or np.sum(np.abs(y-y[G][0])<=1e-14*max(1,np.abs(y).max()))>1): out[G]=True
    return out
def part(D,y,g):
    """the part of the loading D g that lies in directions which rows of one value alone read"""
    out=np.zeros(len(D)); L_=np.linalg.norm(D,axis=0); L_=np.where(L_>0,L_,1.)
    U,S,Vt=np.linalg.svd(D/L_,full_matrices=False); k=S>1e-6*S[0]; Q=U[:,k]; c=Q.T@(D@g)
    codes=np.unique(y,return_inverse=True)[1]; cnt=np.bincount(codes)
    for v in np.flatnonzero(cnt>1):
        m=codes==v; own=Q[m]
        if np.vdot(own,own)<=1-1e-6: continue
        h,W=np.linalg.eigh(own.T@own); A=W[:,h>1-1e-6]
        if A.shape[1]: out[m]+=own@A@(A.T@c)
    return out
TIE=.8; GAP=.5; Z=1.; CAPE=True; NET=True; BOUND=True; ENT=True
def eff(x): return (x@x)**2/np.sum(x**4)
def one(l,eta,ep,y,s2,c):
    """per side: silent variance, excess of the varying leading set, its variance"""
    r=[]; top=np.abs(l).max(initial=0); vy=np.var(y); used=np.zeros(len(l),bool); tol=1e-14*max(1,np.abs(y).max())
    def vb(x,v):
        if not BOUND: return s2
        o=np.abs(y-v)>tol
        return min(s2,3/eff(x)*np.mean((y[o]-v)**2)) if o.any() else s2
    for sg in(1,-1):
        S=E=V=0.; ix=np.flatnonzero(l*sg>1e-9*top)
        if len(ix):
            o=ix[np.argsort(-np.abs(l[ix]),kind='stable')]; cs=np.cumsum(l[o]**2); m=min(np.searchsorted(cs,c*cs[-1]*(1-1e-12)),len(o)-1)
            G=ix[np.abs(l[ix])>=abs(l[o[m]])*min(TIE,1-1e-9)]; v=y[G][0]; same=np.abs(y-v)<=tol
            if np.ptp(y[G])<=tol and ((len(G)>2) or same.mean()>=.05):
                S+=vb(l[G],v)*np.sum(eta[G]**2); used[G]=True
            elif np.ptp(y[G])>tol:
                K=G; q=np.abs(l[o]); j=np.flatnonzero(q[1:]<=GAP*q[:-1]*(1+1e-12))   # a top group: above the first gap that leaves three entries with half of the side
                j=j[(j>1)&(cs[j]>=.5*cs[-1]*(1-1e-12))]
                if len(j):
                    H=o[:j[0]+1]
                    if np.ptp(y[H])<=tol: S+=vb(l[H],y[H][0])*np.sum(eta[H]**2); used[H]=True; K=np.setdiff1d(G,H)
                if len(K) and np.ptp(y[K])>tol: e=eta[K]**2*((y[K]-y[K].mean())**2-vy); E=e.sum(); V=np.sum((eta[K]**2*(y[K]-y[K].mean())**2)**2)
        for v in np.unique(y[(ep!=0)&~used]):
            q=(ep*sg>0)&~used&(np.abs(y-v)<=tol)
            if q.any(): S+=vb(ep[q],v)*np.sum(ep[q]**2)
        r.append((S,E,V))
    return np.array(r)
def share2(blocks,rep):
    out=[]
    for c in CUTS:
        t=sum(one(*b,c) for b in blocks); hid=0.
        for S,E,V in t: hid+=max(0.,S-(max(0.,(min(E,np.sqrt(V)) if CAPE else E)+Z*np.sqrt(V)) if NET else 0.))
        out.append(hid/(hid+rep) if hid+rep>0 else 1.)
    return out
def blocks_long(a):
    data,model,fits=CAP['a']; jac=CAP['p'][1]; n,C,p=model.design.shape; w=np.asarray(data.weights); g=np.linalg.inv(jac).T@a
    obs,val=M.cell_outcomes(data,fits); obs=obs&(w[:,None]*model.weights>0)
    F=np.zeros(obs.shape); F[obs]=part(model.design[obs],val[obs],g); B=[]
    for t in range(1,max(f.horizon for f in fits)+1):
        eta=np.zeros(n); fe=np.zeros(n); hm=np.zeros(n); r2=[]; y=np.full(n,np.nan)
        for k,f in enumerate(fits):
            if f.horizon<t or (not data.is_survival and f.horizon!=t): continue
            nd=[q for q in f.scored_nodes if q.time==t][0]; m=nd.trained_on&(nd.clever!=0)&(model.weights[:,k]>0)
            lk=w*model.weights[:,k]*(model.design[:,k]@g)*m; z=lk*nd.clever; hm=np.maximum(hm,w*np.abs(nd.clever)*m); eta+=z
            sh=(data.event_by(t)>0)|(f.horizon==t) if data.is_survival else np.ones(n,bool); fe+=w*model.weights[:,k]*nd.clever*F[:,k]*(sh&m)
            yy=np.asarray(data.event_by(t,f.cause) if data.is_survival else data.outcome_at(t),float); y[m]=yy[m]
            r2.append(SC*(f.steps[t-1].pseudo_outcome-f.steps[t-1].targeted)[m])
        if not r2: continue
        l=np.divide(eta,hm,out=np.zeros(n),where=hm>0); m=np.isfinite(y); B.append((l[m],eta[m],fe[m],y[m],np.mean(np.concatenate(r2)**2)))
    return B
_summ=summ
def summ(res,contr,truth):
    out=_summ(res,contr,truth); IC=np.column_stack([np.asarray(e.influence_curve) for e in res.estimates.values()])
    for o,a in zip(out,np.atleast_2d(contr)):
        for c,v in zip(CUTS,share2(blocks_long(np.asarray(a,float)),REP(IC@a))): o['c%g'%c]=v
        # largest one-valued: exact silent part only
    return out
