import sys,os,time,warnings,json
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
P='/home/user/cleverly-beta-plans/rows/X140/probes/proto_surv.py'
src=open(P).read()
HEAD=src.split("n,w,T,h=map")[0]; exec(HEAD)
FAST="orig=C._HazardSelector.position"+src.split("orig=C._HazardSelector.position")[1].split("parts={}\ndef both")[0]
FAST=FAST.replace("    out=np.ones((m.data.n,h)); cols","    if not f.converged: return m.retention(branch,train,terms).retention[:,:h,a]\n    out=np.ones((m.data.n,h)); cols"); assert "not f.converged" in FAST
exec(FAST); parts={}
def make(n,w,T,h,seed,strong=1.,mode="",cens=True,**kw):
    rng=np.random.default_rng(seed); W=rng.normal(size=(n,w)); W[:,w//2:]=(W[:,w//2:]>0)
    b=strong*np.r_[.5,-.4,np.zeros(w-2)]
    if mode=="onehot": W[:,0]=(W[:,0]>0); W[:,2]=1-W[:,0]
    if mode=="scaled": W[:,2]=-1.7*W[:,0]+.3
    if mode=="dup": W[:,2]=W[:,0]
    A=rng.binomial(1,1/(1+np.exp(-W@b))); hz=1/(1+np.exp(3-.5*(W@b)+.4*A)); c=1/(1+np.exp(3.5-.4*(W@b)-.2*A))*cens
    if mode=="leak": W[:,2]=2.*A+1
    ev=np.full(n,T); d=np.zeros(n,int); alive=np.ones(n,bool)
    for k in range(1,T+1):
        X=alive&(rng.random(n)<c)&(k>1); ev[X]=k-1; alive&=~X
        E=alive&(rng.random(n)<hz); ev[E]=k; d[E]=1; alive&=~E
    df=pd.DataFrame(W,columns=[f"W{i}" for i in range(w)]); df["time"]=ev.astype(float); df["event"]=d; df["A"]=A
    return LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=[f"W{i}" for i in range(w)])
def fit(data,h,**kw):
    return SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[h],**{**dict(selection_folds=2,random_state=0),**kw}).fit(data)
# --- B4 warm fits in their own cache
WG={}
ETA=15.
def warm(blocks,active,target,weights,coef0):
    real=np.zeros
    first=[True]
    def z(shape,*a,**k):
        if first[0] and shape==coef0.size: first[0]=False; return coef0.copy()
        return real(shape,*a,**k)
    np.zeros=z
    try:
        with np.errstate(all="ignore"): return C._newton_passes(blocks,active,target,weights)
    finally: np.zeros=real
stat={"warm":0,"cold":0,"warmconv_coldnot":0}
def warmfits(m,mech,branch,train,terms,parent):
    key=(id(m),mech,branch,terms)
    if key in WG: return WG[key]
    cache=m._g1 if mech==0 else m._g2; fitter=m._fit_treatment if mech==0 else m._fit_retention
    cold=cache.get((branch,terms))
    if cold is None: cold=cache[(branch,terms)]=fitter(branch,train,terms)
    par=cache.get((branch,parent)); out=[]
    if par is None: par=cache[(branch,parent)]=fitter(branch,train,parent)
    new=[t for t in terms if t not in parent][0]; pos=terms.index(new)
    for (fold,fr,pred),cp,pp in zip(m._splits(branch,train),cold.parts,par.parts):
        cf,pf=(cp[1],pp[1]) if mech==0 else (cp[2],pp[2])
        fitted=() if mech==0 else cp[3]
        nf=cf
        if cf is not None:
            off=(1 if mech==0 else len(fitted))
            if mech==0 and pf is None:
                pa=np.array([True]); 
                pc=np.array([np.log(pp[2]/(1-pp[2]))]) if 0<pp[2]<1 else None; pconv=pc is not None
            else: pa,pc,pconv=pf.active,pf.coef,pf.converged
            want=np.insert(pa,off+pos,True)
            if pconv and (want==cf.active).all():
                full=np.zeros(pa.size); full[pa]=pc; full=np.insert(full,off+pos,0.)
                if mech==0:
                    cols=[m.covariates.index(t) for t in terms]; X=np.column_stack([np.ones(fr.sum()),m.data.baseline[fr][:,cols]])[:,cf.active]
                    BL=lambda:iter([(slice(None),X)])
                    f=warm(BL,cf.active,(m.observed==1).astype(float)[fr],m.data.weights[fr],full[cf.active])
                else:
                    mem=[np.flatnonzero(m.eligible[:,k]&fr) for k in fitted]
                    D=C._StackedDesign(m.data.baseline,m.observed,mem,tuple(fitted),[None if t==C.TREATMENT_TERM else m.covariates.index(t) for t in terms],m.block_rows)
                    BL=lambda:D.blocks(cf.active)
                    f=warm(BL,cf.active,np.concatenate([m.censored[r,k] for r,k in zip(mem,fitted)]).astype(float),np.concatenate([m.data.weights[r] for r in mem]),full[cf.active])
                if f.converged and max(float(np.max(np.abs(x@f.coef))) for _,x in BL())<=ETA:
                    nf=f; stat["warm"]+=1; stat["warmconv_coldnot"]+=(not cf.converged)
                else: stat["cold"]+=1
            else: stat["cold"]+=1
        out.append((cp[0],nf,cp[2]) if mech==0 else (cp[0],cp[1],nf,cp[3]))
    WG[key]=replace(cold,parts=tuple(out),converged=all(((q[1] if mech==0 else q[2]) is None) or (q[1] if mech==0 else q[2]).converged for q in out)); return WG[key]
class View:  # mechanisms seen by the trial score: trial cache for the moved mechanism, accepted (cold) cache for the other
    pass
def fastwarm(s,plan,branch,train,terms,move,start,horizon,weights):
    m=s.mechanisms
    if move is not None:
        mech=0 if move[0]=="g1" else 1
        parent=tuple(t for t in terms[mech] if t!=move[1])
        cache=m._g1 if mech==0 else m._g2
        w=warmfits(m,mech,branch,train,terms[mech],parent)
        cold=cache[(branch,terms[mech])]; cache[(branch,terms[mech])]=w; last.clear()
        try: return fast(s,plan,branch,train,terms,start,horizon,weights,parts)
        finally: cache[(branch,terms[mech])]=cold; last.clear()
    last.clear(); return fast(s,plan,branch,train,terms,start,horizon,weights,parts)
st2={}
def install(kind):
    st2.clear(); st2.update(n=0,maxrel=0.,mism=0,nonconv=0); parts.clear(); last.clear(); WG.clear()
    def position(self,plan,branch,train,terms,move,start,horizon,weights,n_steps):
        r=orig(self,plan,branch,train,terms,move,start,horizon,weights,n_steps)
        q,cv,it=(fastwarm(self,plan,branch,train,terms,move,start,horizon,weights) if kind=="B1234" else fast(self,plan,branch,train,terms,start,horizon,weights,parts))
        st2["n"]+=1; st2["maxrel"]=max(st2["maxrel"],abs(q-r.risk)/abs(r.risk)); st2["mism"]+=int(it!=r.record.n_iter or cv!=r.record.converged); st2["nonconv"]+=not r.record.converged
        return replace(r,loss=q-r.penalty)
    C._HazardSelector.position=orig if kind=="base" else position
def cmp(data,h,kind,**kw):
    install("base"); r0=fit(data,h,**kw); install(kind); r1=fit(data,h,**kw); C._HazardSelector.position=orig
    o=dict(kind=kind,sel=[],est=float(0))
    for k in r0.selection:
        a,b=r0.selection[k],r1.selection[k]
        o["sel"].append(dict(k=str(k),moves=a.moves==b.moves,steps=a.n_steps==b.n_steps,selected=(a.selected,b.selected),terms=a.selected_terms==b.selected_terms, s0=a.n_steps if a.n_steps!=b.n_steps else 0,s1=b.n_steps if a.n_steps!=b.n_steps else 0))
    f0,f1=r0.to_frame(),r1.to_frame(); x=f0.select_dtypes("number").to_numpy(float); y=f1.select_dtypes("number").to_numpy(float)
    o["est"]=float(np.nanmax(np.abs(x-y)/np.maximum(1e-300,np.abs(x)))); o["bitwise"]=bool(f0.select_dtypes("number").equals(f1.select_dtypes("number")))
    o.update({k:float(v) for k,v in st2.items()}); return o
