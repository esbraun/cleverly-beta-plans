import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import sim, surv, laws
from sim import *
import cleverly.longitudinal.hazard as H, cleverly.longitudinal.blip as B
from cleverly.longitudinal import SDR, BlipProjection
HC={}
def pc_model(): return None
def M_CAP(): return CAP2['a']
CAP2={}
_hr=H.read_constant_cells
def hrc(data,model,fits): CAP2['a']=(data,model,fits); return _hr(data,model,fits)
H.read_constant_cells=hrc
_h=H.correct_working_model
def hc(pieces,jac,data,**k): HC['h']=(pieces,jac,data); return _h(pieces,jac,data,**k)
H.correct_working_model=hc
_b=B.correct_working_model
def bc(pieces,jac,data,**k):
    c=_b(pieces,jac,data,**k); HC.setdefault('b',[]).append((pieces,jac,data,c)); return c
B.correct_working_model=bc
def evcount(cols):
    """cols: list of (v,y) per node"""
    vals=np.unique(np.concatenate([y for _,y in cols]))
    if len(vals)>50: vals=pd.Series(np.concatenate([y for _,y in cols])).value_counts().index[:3]
    return min(sum(v[y!=q].sum()*v.sum()/(v**2).sum() for v,y in cols if v.sum()>0) for q in vals)
import os; COEF=1 if os.environ.get('COEF')=='d' else 2
def hazone(name,seed):
    HC.clear(); o=surv.one('haz-'+name,seed)[0]
    if o['coef']<0: return [o]
    (pc,_),jac,data=HC['h']; r=np.arange(data.n); U=pc.design(r)*pc.score(r)[:,:,None]; h=(U@np.linalg.inv(jac).T[:, 2]) if False else U@(np.linalg.inv(jac).T@np.eye(3)[COEF])
    cols=[]
    for t in range(U.shape[1]):
        risk=~np.isnan(np.asarray(data.event_by(t+1),float)); ev=np.asarray(data.event_by(t+1),float); v=h[:,t]**2
        cols.append((v[v>0],ev[v>0]))
    B_=[]; model=pc_model(); g=np.linalg.inv(jac).T@np.eye(3)[COEF]; data2,model,fits=M_CAP(); w=np.asarray(data.weights); n=data.n
    obs,val=M.cell_outcomes(data2,fits); obs=obs&(w[:,None]*model.weights>0); F=np.zeros(obs.shape); F[obs]=sim.part(model.design[obs],val[obs],g)
    res=np.asarray(pc.residual)
    for t in range(1,U.shape[1]+1):
        l=np.zeros(n); lp=np.zeros(n)
        for k,f in enumerate(fits):
            m=[q for q in f.scored_nodes if q.time==t][0].trained_on; l+=w*model.weights[:,k]*(model.design[:,k]@g)*m; ev0=np.asarray(data.event_by(t),float); lp+=w*model.weights[:,k]*F[:,k]*(m&((ev0>0)|(f.horizon==t)))
        ev=np.asarray(data.event_by(t),float); m=l!=0; e1=h[:,t-1]
        B_.append((l[m],e1[m],np.divide(e1*lp,l,out=np.zeros(n),where=l!=0)[m],ev[m],np.mean(res[m,t-1]**2)))
    rep=(o['se']*n)**2
    for c,v in zip(sim.CUTS,sim.share2(B_,rep)): o['c%g'%c]=v
    o['s2']=0; o['e2']=evcount(cols); o['e']=0; o['law']='haz-'+name; o['A']=False; return [o]
def end(kind,law,seed):
    K=12
    if '@' in law: law,K=law.split('@'); K=int(K)
    law0=law+'@%d'%K
    warnings.simplefilter('ignore'); HC.clear()
    r=np.random.default_rng(seed); n=600;k=K; b=law[0]=='b' or law=='low'; l=law.lstrip('b')
    a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.; x=r.normal(size=n); v=np.zeros(n); v[:k]=1
    if l in('dose','low'): v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k)
    u_=r.uniform(.5,1.5,n) if l=='effn' else r.uniform(0,2,n)
    if l=='effw': u_=r.uniform(.5,1.5,n); pr=np.where(v==1,.1+.8*a2,.3+.2*a2); t=.6
    if l in('eff','effn'): pr=np.where(v==1,.1+.4*a2,.3+.2*a2); t=.2
    elif l!='effw': pr=(.3-.25*v if l=='low' else .3-.2*v if l=='dose' else np.where(v==1,.1,.5)); t=0
    y=r.binomial(1,pr)*(1. if b else u_)
    f=pd.DataFrame(dict(V=v,X=x,A=a,A2=a2,Y=y))
    d=LongitudinalData.from_frame(f,outcome='Y',treatment=['A','A2'],baseline=['V','X'],time_varying=[[],[]])
    kw=dict(outcome_learner=LogisticRegression(C=1e6) if b else LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False)
    if not b: kw['q_bounds']=(0,2)
    nm=f'{kind}-{law0}'
    try:
        if kind in('ips','ipq'):
            from cleverly.longitudinal import IPSI; from cleverly.interventions import Incremental
            inter=law0.startswith('x') 
            def des(label,h,data):
                V=np.asarray(data['V'],float); s=1. if 'hi' in str(label) else 0.; return np.column_stack([np.ones_like(V),np.full_like(V,s),V]+([s*V] if kind=='ips' else []))
            kw['pseudo_learner']=LinearRegression()
            res=IPSI({'lo':Incremental(.5),'hi':Incremental(2.)},msm=MSM(design=des,terms=('1','d','v','dv') if kind=='ips' else ('1','d','v'),design_kind='known',link='identity'),**kw).fit(d)
            sim.SDRMODE=True; sim.SC=1. if b else 2.
            hi=v>.5; mx=hi&(a!=a2); q0=np.quantile(v[hi],.25); G0=dict(const=np.ptp(y[hi])==0,top=bool(np.ptp(y[hi&(v>=q0)])==0 or (mx.any() and np.ptp(y[mx])==0)))
            return [dict(law=nm,coef=i,seed=seed,**G0,**z) for i,z in enumerate(summ(res,np.eye(4)[[2,3]] if kind=='ips' else np.eye(3)[[2]],[{'plain':-.4,'dose':-.2,'low':-.25}[l],0.]))]
        if kind=='sdr':
            def des(label,h,data):
                V=np.asarray(data['V'],float); return np.column_stack([np.ones_like(V),np.full_like(V,1. if 'always' in str(label) else 0.),V])
            if not b: kw['pseudo_learner']=LinearRegression()
            else: kw['pseudo_learner']=LinearRegression()
            res=SDR({'never':0,'always':1},msm=MSM(design=des,terms=('1','d','v'),design_kind='known',link='identity'),**kw).fit(d)
            sim.SDRMODE=True; sim.SC=1. if b else 2.
            z=(v>.5)&(a==a2); q0=np.quantile(v[z],.25); G0=dict(const=np.ptp(y[z])==0,top=np.ptp(y[z&(v>=q0)])==0)
            return [dict(law=nm,coef=0,seed=seed,**G0,**summ(res,np.eye(3)[[2]],[{'plain':-.4,'dose':-.2,'low':-.25}[l]])[0])]
        kw['pseudo_learner']=LinearRegression()
        res=BlipProjection(nodes=[2],features={2:['V','X']},**kw).fit(d)
        key=[q for q in res.estimates if 'V' in q][0]; e=res.estimates[key]; cb=e.deciding[0].coefficients
        pieces,jac,data,cor=HC['b'][-1]; pc=pieces[-2]; g=pc.loading.T@np.linalg.inv(jac).T@cb
        h=(np.asarray(pc.score)[:,:,None]*np.asarray(pc.design))@g; rr=pc.residual; s2=(rr[np.asarray(pc.score)!=0]**2).mean()
        vi=(h**2*s2).sum(1); D=np.column_stack([np.ones(n),v,x]); D=np.hstack([D*(a2==1)[:,None],D*(a2==0)[:,None]])
        fl=one_value_rows(D,np.ones(n),y); p1=pieces[-1]; root=L._piece_block(p1,np.arange(n))[1]; o=((root@(p1.loading.T@np.linalg.inv(jac).T@cb))**2).sum()
        ic=e.influence_curve; ph=(np.column_stack([np.ones(n),v,x])@cb); l=ph*(2*a2-1); eta=h.sum(1)
        cc=sim.share2([(l,eta,np.divide(eta*sim.part(D,y,np.concatenate([cb,-cb])),l,out=np.zeros(n),where=l!=0),y,s2)],np.sum(ic**2))
        se=np.sqrt(np.sum(ic**2))/n; df=cor.design.deciding_dfs(cb[None])[0]; crit=stats.t.ppf(.975,df) if df<39 else 1.96
        Zr=np.column_stack([np.ones(n),x]); rv=np.abs(v-Zr@np.linalg.lstsq(Zr,v,rcond=None)[0]); sets=[(v>.5)&(a2==q) for q in(0,1)]
        cst=any(np.ptp(y[q])==0 for q in sets if q.any()); tp=any(np.ptp(y[q&(rv>=np.quantile(rv[q],.25))])==0 for q in sets if q.any())
        return [dict(law=nm,coef=0,seed=seed,const=cst,top=tp,shown=e.supplies_inference,A=False,s=vi[fl].sum()/(vi.sum()+o),e=evcount([(vi[vi>0],y[vi>0])]),rows=0,se=se,est=e.psi,truth=t,s2=0.,e2=evcount([(vi[vi>0],y[vi>0])]),**{'c%g'%c:q for c,q in zip(sim.CUTS,cc)},cov=abs(e.psi-t)<=crit*se)]
    except Exception as ex: return [dict(law=nm,coef=-1,seed=seed,err=repr(ex)[:200])]

def compzone(name,seed):
    """a hazard fit with two causes: blocks by node and cause, netted within a cause"""
    HC.clear()
    try: o=surv.comp(name,seed)[0]
    except Exception as e: return [dict(law=name,coef=-1,seed=seed,err=repr(e)[:150])]
    (pc,_),jac,data=HC['h']; r=np.arange(data.n); g=np.linalg.inv(jac).T@np.eye(6)[2]; U=(pc.design(r)*np.asarray(pc.score(r))[:,:,None])@g; res=np.asarray(pc.residual)
    data2,model,fits=CAP2['a']; w=np.asarray(data.weights); n=data.n; J=2; T=U.shape[1]//J; rep=(o['se']*n)**2; hid=np.zeros(len(sim.CUTS)); y0=res
    for j,c in enumerate('RD'):
        B_=[]; Yc=[np.asarray(data.event_by(t,c),float) for t in range(1,T+1)]; prev=np.zeros(n)
        obs=np.zeros((n,len(fits)),bool)
        for k,f in enumerate(fits):
            nd=f.scored_nodes; obs[:,k]=nd[-1].trained_on
        F=np.zeros(obs.shape); val=np.repeat(np.nan_to_num(Yc[-1])[:,None],len(fits),1)
        if obs.any(): F[obs]=sim.part(model.design[obs],val[obs],g[:3])
        for t in range(1,T+1):
            l=np.zeros(n); lp=np.zeros(n)
            for k,f in enumerate(fits):
                m=f.scored_nodes[t-1].trained_on; l+=w*model.weights[:,k]*(model.design[:,k]@g[:3])*m; lp+=w*model.weights[:,k]*F[:,k]*(m&(t==T))
            e1=U[:,(t-1)*J+j]; ev=np.nan_to_num(np.asarray(data.event_by(t,c),float)); m=l!=0
            B_.append((l[m],e1[m],np.divide(e1*lp,l,out=np.zeros(n),where=l!=0)[m],ev[m],np.mean(res[m,(t-1)*J+j]**2)))
        q=np.array(sim.share2(B_,rep)); hid+=rep*q/(1-q)
    for c,v in zip(sim.CUTS,hid/(hid+rep)): o['c%g'%c]=v
    o['s2']=0;o['e2']=9; return [o]
