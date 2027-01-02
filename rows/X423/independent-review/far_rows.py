import warnings, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly as c
from cleverly.estimators import TMLE, DRTMLE, CTMLE
from cleverly.riesz import DirectRiesz
from cleverly.riesz.engine import RieszTMLE
from cleverly.learners.crossfit import Folds
from cleverly.msm import MSM
warnings.simplefilter("ignore")
lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-11)
def asg(n,V):
    return np.r_[np.arange(240)%V, np.repeat([0,1],[50,10])][:n]
old=TMLE._folds
def _f(self,data,seed=None):
    o=old(self,data,seed)
    return o if o.is_single else Folds(asg(data.n,o.n_folds),o.n_folds)
TMLE._folds=_f
base=dict(outcome_learner=lr,treatment_learner=lr,random_state=1,simultaneous=False)
red=dict(reduced_outcome_learner=LinearRegression() ,reduced_treatment_learner=lr,reduced_mechanism_residual_learner=LinearRegression())
R={}
for cf in (False,True):
  for rule in ("relative","scaled_var"):
    R[f"dr cf={cf} {rule}"]=lambda cf=cf,rule=rule:DRTMLE(**base,**red,cross_fit=cf,**({"n_folds":5} if cf else {}),stopping=rule,estimands=("ate",))
for rule in ("scaled_var","sample_size"):
  for t in ("one_step","iterative"):
    R[f"msm fold {rule} {t}"]=lambda rule=rule,t=t:TMLE(**base,n_folds=5,targeting_scheme="fold",stopping=rule,targeting=t,msm=MSM.linear(doses=(0,1)) if 0 else None,estimands=("ate","rr","att"))
  R[f"ctmle {rule}"]=lambda rule=rule:CTMLE(estimands=("ate",),**base,strategy="ordered",ordering=("W","V"),selection_folds=2,selection_split=None,cross_fit=False,stopping=rule,targeting="one_step")
R["riesz direct"]=lambda:RieszTMLE(outcome_learner=lr,n_folds=5,random_state=1,simultaneous=False,estimands=("ate",),representer=DirectRiesz(penalty=.75) )
def go(name,far):
    out=[]
    for i in range(6):
        r=np.random.default_rng([78,i]); n=240
        w=r.normal(size=n); v=r.normal(size=n); a=r.binomial(1,1/(1+np.exp(-1.2*w+.3*v)))
        y=r.binomial(1,1/(1+np.exp(-.5+a*.6+w+.8*a*w*w-.3*v)))
        d=pd.DataFrame(dict(Y=y,A=a,W=w,V=v,wt=1.0+(np.arange(n)%3)))
        z=d.iloc[:60].assign(wt=0.0)
        if far: z=z.assign(W=r.uniform(-9,9,60),V=r.uniform(-9,9,60),Y=1-z.Y,A=r.binomial(1,.5,60))
        e=pd.concat([d,z],ignore_index=True)
        fs=[]
        for x in (d,e):
            est=R[name]()
            if "ctmle" in name: est.selection_split=(np.arange(len(x))%2)
            fs.append(est.fit(x,outcome="Y",treatment="A",covariates=["W","V"],weights="wt").single())
        u,q=fs
        out.append(max(abs(u.estimates[k].psi-q.estimates[k].psi)/(.07 if "ctmle" in name else u.estimates[k].std_error) for k in u.estimates))
    return max(out)
for k in [k for k in R if k[:2] in ("dr","ct")]:
    for far in (0,1):
        try: print(k,"far" if far else "near","%.1e"%go(k,far),flush=True)
        except Exception as ex: print(k,far,type(ex).__name__,str(ex)[:200],flush=True)
