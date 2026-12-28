"""IPSI: plan's U, and how far the estimate really moves when the outcome model moves in the empty history."""
import sys, proto3 as z; from uw import *; install()
from cleverly.interventions import Incremental,Stochastic
from cleverly.longitudinal import IPSI
from sklearn.dummy import DummyClassifier
def law(seed,n=2000,strong=.98):
    g=np.random.default_rng(seed); w=np.arange(n)%2
    a=(g.random(n)<np.where(w,strong,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,.05,n); v=g.binomial(1,.18,n)
    return pd.DataFrame(dict(W=w,A1=a,A2=b,Y=v))
d=law(91); L=lambda f,n:Stochastic(f,n,density_kind="known")
late=L(lambda h:(lambda p:np.c_[1-p,p])(np.where(np.asarray(h["A1"])==0,.6,.5)),"late")
plans={"tilt .5":Incremental(.5),"tilt 1":Incremental(1.),"tilt 2":Incremental(2.),"tilt 100":Incremental(100.),
 "tilt 2, then 1":DynamicRegimen("a",(Incremental(2.),1)),"tilt 2, then policy":DynamicRegimen("b",(Incremental(2.),late)),"policy, then tilt 2":DynamicRegimen("c",(L(lambda h:np.tile([.5,.5],(len(h),1)),"f"),Incremental(2.)))}
for tn,tr in (("constant",DummyClassifier()),("logistic",lr())):
  for nm,p in plans.items():
    out=[]
    for D in (0,.1):
      r=IPSI({nm:p} if not isinstance(p,Incremental) else [p],outcome_learner=Bump(D,((0,1),(0,))),treatment_learner=tr,pseudo_learner=LinearRegression(),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
      e=next(iter(r.estimates.values())); f=next(iter(r.fits.values())); out.append(e)
    dt=CAP["data"]; pl=next(iter(CAP["plans"].values())); e=out[0]
    new=z.unit(f).sum(1).mean()



    print(f"{tn:9s} {nm:20s} U {new:.4f} move {(out[1].psi-e.psi)/.1:.4f}")
