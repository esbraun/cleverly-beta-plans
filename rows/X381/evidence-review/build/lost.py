# own delta and tau (plan 2, "When the difference is lost"), against _pair_lost
import warnings; warnings.simplefilter("ignore")
import numpy as np,pandas as pd
from cleverly import effect_curves as ec, ReplicateDesign
from tests.unit.test_score_silent_cells import assess
from tests.unit.test_replicate_weights import _jk1
hold=[]; s0=ec._pair_lost
def spy(*a): r=s0(*a); hold.append((a,r)); return r
ec._pair_lost=spy
bad=0;cnt=0;ref=0
for seed in range(6):
  for kind in("iid","wt","cl","both","jk"):
    r=np.random.default_rng(seed); n=600; W=r.uniform(-1,1,n); S=.15+.25*W; g=np.arange(n)%40
    d=pd.DataFrame(dict(W=W,S=S,A=r.integers(0,2,n)*1.,psu=g,wt=1.+r.integers(0,3,n)))
    if kind in("wt","both"): d.loc[::11,"wt"]=0
    d["Y"]=r.binomial(1,1/(1+np.exp(.5-1.5*d.A*(abs(W)>.5))))*1.
    kw={}
    if kind in("wt","both"): kw["weights"]="wt"
    if kind in("cl","both"): kw["cluster"]="psu"
    if kind=="jk":
        d["wt"]=1.; R=pd.DataFrame(_jk1(g),columns=[f"r{j}" for j in range(40)]); d=pd.concat([d,R],axis=1); kw=dict(weights="wt",replicates=ReplicateDesign(tuple(R),"JK1"))
    for sc in("difference","log_ratio"):
      for eps in(1e-11,2e-10,1e-9):
        hold.clear(); u=np.where(abs(W)>.5,1.,-1.)
        try: assess(d.assign(Z=S+eps*u),sc,**kw)
        except Exception as e: ref+=1
        if not hold: continue
        (D,p,w,pr,curve),(de,ta)=hold[0]
        ok=w>0; H=lambda t,q:w*(p.weight_t*t+p.weight_r*q)
        B=np.vstack([p.numerators_t,p.numerators_r]); lt,lr=[np.where(ok,x,0)/pr.size for x in pr.risk]
        l=np.r_[lt,lr]; res=l-B@np.linalg.lstsq(B,l,rcond=None)[0]; a,b=res[:n],res[n:]
        V=w*(p.weight_t*(p.y-p.q_t)*a+p.weight_r*(p.y-p.q_r)*b)
        def se(x):
            x=x-w*x.mean() if kind in("cl","both","jk") else x-x.mean()
            if kind in("cl","both"): t=np.bincount(g,x,40); return np.sqrt(40/39*np.sum(t**2))/n
            if kind=="jk": t=np.bincount(g,x,40); return np.sqrt(40/39*np.sum((t-t.mean())**2))/n
            return np.sqrt(np.sum(x**2))/n
        my=(np.linalg.norm(H(a,b))/np.linalg.norm(H(lt,lr)),(abs(V.mean())+2*se(V))/se(curve/pr.size))
        cnt+=1; q=max(abs(my[0]/de-1),abs(my[1]/ta-1) if ta else 0)
        if q>.03: bad+=1; print(seed,kind,sc,eps,my,(de,ta))
print("compared",cnt,"off by >3%",bad,"refused",ref)
