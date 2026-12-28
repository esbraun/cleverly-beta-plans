"""Late start: nobody who skipped treatment at visit 1 starts later. The policy starts them. Three visits, n=2000, in sample."""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE, DynamicRegimen
ex=lambda x:1/(1+np.exp(-x))
T=3
# hazard: starting treatment late does nothing (b_late), a term nobody can estimate
def haz(k,w,a,prev,late): return ex(-2.2+.5*w-1.2*a*prev_on(k,a,prev,late)+0*k)
def prev_on(k,a,prev,late): return np.where(late,LATE,1.)
LATE=0.
def draw(n,seed,start=0.):
    r=np.random.default_rng(seed); w=r.integers(0,2,n).astype(float); d={"W":w}; op=np.ones(n,bool); prev=np.zeros(n); first=None
    for k in range(1,T+1):
        p=ex(-.2+.4*w) if k==1 else np.where(prev==1,.8,start)
        a=(r.random(n)<p).astype(float)
        if k==1: first=a
        y=r.random(n)<haz(k,w,a,prev,(first==0))
        d[f"A{k}"]=np.where(op,a,np.nan); d[f"Y{k}"]=np.where(op,y,1.); op=op&~y; prev=a
    return pd.DataFrame(d)
def mk(p1,late,stay):
    def f1(h): return np.tile([1-p1,p1],(len(h),1))
    def later(k):
        def f(h):
            p=np.where(np.asarray(h[f"A{k-1}"])==1,stay,late); return np.c_[1-p,p]
        return f
    S=lambda f,n:Stochastic(f,n,density_kind="known")
    return DynamicRegimen("late",(S(f1,"a"),S(later(2),"b"),S(later(3),"c")))
def truth(p1,late,stay):
    import itertools; tot=0
    for w in (0.,1.):
        for u in itertools.product((0,1),repeat=T):
            m=1.;s=1.
            for k,a in enumerate(u,1):
                p=p1 if k==1 else (stay if u[k-2] else late); m*=p if a else 1-p
                s*=1-float(haz(k,w,a,None,u[0]==0))
            tot+=.5*m*(1-s)
    return tot
def lr(): return LogisticRegression(C=np.inf,max_iter=1000)
def fit(d,reg,model="hazard",**kw):
    o=dict(reference="never",horizons=[3],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False)
    if model=="hazard": o.update(survival_model="hazard",targeting="iterative")
    else: o.update(pseudo_learner=LinearRegression())
    o.update(kw)
    return LTMLE({"late":reg,"never":0},**o).fit(d,outcome=[f"Y{k}" for k in range(1,T+1)],treatment=[f"A{k}" for k in range(1,T+1)],baseline=["W"])
if __name__=="__main__":
    P=(.5,.3,.8); print("truth",truth(*P))
    for model in ("hazard","iter"):
        r=fit(draw(2000,1),mk(*P),model)
        for k,e in r.estimates.items(): print(model,k,round(float(e.psi),4),np.round(e.ci,4),e.inference,getattr(e,"support",None))
        print(str(r.summary())[:2500])
