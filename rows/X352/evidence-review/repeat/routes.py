"""Small checks on X334's build: residual_block of a tilt, the one-name covariance of a repeated fit, and contrasts of two derived estimates."""
import warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd,inspect
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
from cleverly.interventions import Rule,Static
import importlib,pkgutil,cleverly
m=next(importlib.import_module(x.name) for x in pkgutil.walk_packages(cleverly.__path__,"cleverly.") if x.name.endswith("_tilt_targeting"))
one=lambda v:np.array([[v]],float);g=one(np.log(.5/.5)-np.log(.2/.8))
print("tilt residual, outcome 1 seen, and missing:",m.residual_block(np.array([1.]),np.array([True]),one(.2),one(.5),g).ravel(),m.residual_block(np.array([0.]),np.array([False]),one(.2),one(.5),g).ravel())
x,v,T=np.array([.8,1,1.2]),.01,.02;l=np.log(x);med=lambda p,w:np.median(np.array(w)+(p-np.median(p))**2)
print("splits .8, 1, 1.2: log ratio %.5f, paf %.3f, R - paf %.3f; curve alone: paf %.3f, R - paf %.3f"%(med(l,(v+T)/x**2),med(1-x,[v+T]*3),med(2*x-1,[4*(v+T)]*3),med(1-x,[v]*3),med(2*x-1,[4*v]*3)))
LR=lambda:L(C=1e6);r=np.random.default_rng(3);n=2000;W=r.binomial(1,.5,n);S=r.binomial(1,.1,n);A=r.binomial(1,.3,n);Y=r.binomial(1,.1+.1*A);d=pd.DataFrame(dict(Y=Y,A=A,W=W,S=S))
def rule(W): return (np.asarray(W["S"])==0).astype(float)
for rep in(1,3):
    kw=dict(outcome_learner=LR(),treatment_learner=LR(),n_folds=5,simultaneous=False,random_state=0,**({"repeats":rep} if rep>1 else {}))
    f=TMLE(estimands=("ey0","ey1","ey_obs","paf","par","rr"),**kw).fit(d,outcome="Y",treatment="A",covariates=["W"]).single();p=next(k for k in f.estimates if k.startswith("paf"));q=next(k for k in f.estimates if k.startswith("par"))
    c=f.covariance([p]);print("repeats",rep,"one-name covariance over variance - 1: %.1e"%(np.asarray(c).ravel()[0]/f.estimates[p]._default_variance()-1))
    R=TMLE(estimands=None,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")],**kw).fit(d,outcome="Y",treatment="A",covariates=["W","S"]).single()
    for nm,res,ks in(("paf and par",f,(p,q)),("policy difference and a mean",R,tuple([k for k in R.estimates if k.startswith("ate")]+[k for k in R.estimates if k.startswith("ey")][:1]))):
        try: e=res.contrast(lambda t:t[0]-t[1],list(ks));print("   contrast of",nm,ks,"accepted:",e.support.label,"added part",getattr(e,"_added",None),"record",e._record is not None,"skew",e.skew_interval)
        except Exception as z: print("   contrast of",nm,type(z).__name__,str(z)[:200])
print(inspect.signature(f.contrast))
