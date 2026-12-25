"""Prototype of the reduced candidate scoring for SurvivalCTMLE (X140 plan, part B)."""
import sys,time,warnings,json
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from dataclasses import replace
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
import cleverly.longitudinal.collaborative as C
import cleverly.longitudinal.hazard as H
from cleverly.longitudinal import LongitudinalData, SurvivalCTMLE
from cleverly.utils.bounds import bound
n,w,T,h=map(int,sys.argv[1:5]); seed=int(sys.argv[5]) if len(sys.argv)>5 else 0
strong=float(sys.argv[6]) if len(sys.argv)>6 else 1.0
rng=np.random.default_rng(seed); W=rng.normal(size=(n,w)); W[:,w//2:]=(W[:,w//2:]>0)
b=strong*np.r_[.5,-.4,np.zeros(w-2)]
A=rng.binomial(1,1/(1+np.exp(-W@b))); hz=1/(1+np.exp(3-.5*(W@b)+.4*A)); c=1/(1+np.exp(3.5-.4*(W@b)-.2*A))
ev=np.full(n,T); d=np.zeros(n,int); alive=np.ones(n,bool)
for k in range(1,T+1):
    X=alive&(rng.random(n)<c)&(k>1); ev[X]=k-1; alive&=~X
    E=alive&(rng.random(n)<hz); ev[E]=k; d[E]=1; alive&=~E
df=pd.DataFrame(W,columns=[f"W{i}" for i in range(w)]); df["time"]=ev.astype(float); df["event"]=d; df["A"]=A
data=LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=[f"W{i}" for i in range(w)])
def fit():
    e=SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[h],selection_folds=2,random_state=0)
    t=time.time(); r=e.fit(data); return r,time.time()-t
stats=dict(full=0.,fast=0.,n=0,maxrel=0.,build=0.,bfast=0.)
orig=C._HazardSelector.position
memo={}
def g1a(m,branch,train,terms,a):
    f=m._g1.get((branch,terms))
    if f is None: f=m._g1[(branch,terms)]=m._fit_treatment(branch,train,terms)
    X=m.data.baseline[:,[m.covariates.index(t) for t in terms]]; p=np.empty(m.data.n)
    for pred,fit,share in f.parts: p[pred]=share if fit is None else C._predict(fit,X[pred])
    return p if a==1 else 1-p
def ret(m,branch,train,terms,a,h):
    f=m._g2.get((branch,terms))
    if f is None: f=m._g2[(branch,terms)]=m._fit_retention(branch,train,terms)
    out=np.ones((m.data.n,h)); cols=[(i,t) for i,t in enumerate(terms)]
    for pred,ac,fit,fitted in f.parts:
        for k in ac:
            if k<h: out[pred,k]=C._HELD_RETENTION
        if fit is None: continue
        full=np.zeros(fit.active.size); full[fit.active]=fit.coef
        ind=np.r_[0.,full[1:len(fitted)]]; te=full[len(fitted):]; idx=np.flatnonzero(pred)
        eta=np.full(idx.size,full[0])
        nz=[(te[i],m.covariates.index(t)) for i,t in cols if t!=C.TREATMENT_TERM]
        if nz: eta=eta+m.data.baseline[np.ix_(idx,[j for _,j in nz])]@np.array([v for v,_ in nz])
        for i,t in cols:
            if t==C.TREATMENT_TERM: eta=eta+te[i]*a
        for q,k in enumerate(fitted):
            if k<h: out[idx,k]=1-expit(eta+ind[q])
    return out
last={}
def fast(s,plan,branch,train,terms,start,horizon,weights,parts):
    m=s.mechanisms; a=s.arm(plan)
    base=s.base[plan.label]; key=(id(m),branch)
    k1=(id(m),branch,terms[0],a); k2=(id(m),branch,terms[1],a,horizon)
    if last.get("k1")!=k1: last["k1"],last["g1"]=k1,g1a(m,branch,train,terms[0],a)
    if last.get("k2")!=k2: last["k2"],last["g2"]=k2,np.cumprod(ret(m,branch,train,terms[1],a,horizon),axis=1)
    lo,hi=m.bounds; inv=1.0/bound(last["g1"][:,None]*last["g2"],lo,hi)
    pk=(id(start),branch,plan.label,horizon)
    if parts.get("pk")!=pk:
        rows=np.flatnonzero((base.observed==a)&(weights>0)); 
        lg=start.logits[rows][:,:horizon,[a]]
        st=H.HazardState(lg, None if start.full is None else start.full[:horizon,[a]])
        inp=replace(base,at_risk=base.at_risk[rows,:horizon],events=base.events[rows,:horizon],observed=np.zeros(rows.size,int),
            inverse=np.empty((rows.size,horizon,1)),q=np.ones((1,rows.size,1)),weights=weights[rows],empty=base.empty[:horizon,[a]],full=base.full[:horizon,[a]])
        other=replace(base,weights=weights*(base.observed!=a))
        parts.update(pk=pk,rows=rows,st=st,inp=inp,const=C.selection_loss(start,other,horizon)[0])
    inp=replace(parts["inp"],inverse=inv[parts["rows"]][:,:,None])
    state,rec=H.solve_per_horizon(parts["st"],inp,horizon,((plan.label,None,horizon),),max_iter=s.max_iter,tol=s.tol,warn=False)
    loss=C.selection_loss(state,inp,horizon)[0]+parts["const"]
    pos=weights>0
    pen=C.source_penalty(inv[pos],s.start.survival[pos][:,:,a],s.start.hazards[pos][:,:,a,0],weights[pos],horizon)
    return loss+pen,rec.converged,rec.n_iter
parts={}
def both(self,plan,branch,train,terms,move,start,horizon,weights,n_steps):
    t=time.perf_counter(); self.mechanisms.treatment(branch,train,terms[0]); self.mechanisms.retention(branch,train,terms[1]) if False else None
    # fit first so neither timing holds the Newton fits
    m=self.mechanisms
    if (branch,terms[1]) not in m._g2: t=time.perf_counter(); m._g2[(branch,terms[1])]=m._fit_retention(branch,train,terms[1]); stats["newton"]=stats.get("newton",0)+time.perf_counter()-t
    t=time.perf_counter(); r=orig(self,plan,branch,train,terms,move,start,horizon,weights,n_steps); stats["full"]+=time.perf_counter()-t
    t=time.perf_counter(); q,cv,it=fast(self,plan,branch,train,terms,start,horizon,weights,parts); stats["fast"]+=time.perf_counter()-t
    stats["n"]+=1; stats["maxrel"]=max(stats["maxrel"],abs(q-r.risk)/abs(r.risk)); 
    stats["mism"]=stats.get("mism",0)+int(cv!=r.record.converged or it!=r.record.n_iter); stats["maxit"]=max(stats.get("maxit",0),it)
    return r

# time a handful of candidates at a wide state, without running the search
import cleverly.longitudinal.collaborative as C2
nt=int(sys.argv[7])  # accepted censoring terms
def rs(selector,horizons):
    s=selector; plan=s.plans[0]; m=s.mechanisms; cov=m.covariates; acc=cov[:nt]
    wts=data.weights*1.0; out={}
    for nm,mv in (("g1",(acc[:3]+(cov[nt],),(C.TREATMENT_TERM,)+acc)),("g1b",(acc[:3]+(cov[nt+1],),(C.TREATMENT_TERM,)+acc)),("g2",(acc[:3],(C.TREATMENT_TERM,)+acc+(cov[nt],))),("g2b",(acc[:3],(C.TREATMENT_TERM,)+acc+(cov[nt+1],)))):
        t=time.perf_counter(); g1a(m,"full",None,mv[0],0); a=time.perf_counter()-t
        t=time.perf_counter()
        if ("full",mv[1]) not in m._g2: m._g2[("full",mv[1])]=m._fit_retention("full",None,mv[1])
        f=time.perf_counter()-t
        t=time.perf_counter(); r=orig(s,plan,"full",None,mv,None,s.start,h,wts,0); full=time.perf_counter()-t
        t=time.perf_counter(); q,cv,it=fast(s,plan,"full",None,mv,s.start,h,wts,parts); fa=time.perf_counter()-t
        out[nm]=dict(full=round(full,2),fast=round(fa,3),g2newton=round(f,2),g1newton=round(a,3),rel=float(f"{abs(q-r.risk)/r.risk:.2g}"),it=it)
    print(json.dumps(dict(nobs=n,T=T,h=h,k2=nt,**out)),flush=True); raise SystemExit
C.run_selection=rs
fit()
