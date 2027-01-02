import warnings, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import Folds
warnings.simplefilter("ignore")
lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-10)
def asg(n):
    a=np.arange(240)%5
    return np.r_[a, np.repeat([0,1],[50,10])][:n]
TMLE._folds=lambda self,data,seed=None: Folds(asg(data.n),5)
def run(rule,wt,scheme,tg="one_step"):
    out=[];th=[]
    for i in range(8):
        r=np.random.default_rng([77,i]); n=240
        w=r.normal(size=n); a=r.binomial(1,1/(1+np.exp(-1.2*w)))
        y=r.binomial(1,1/(1+np.exp(-.5+a*.6+w+.8*a*w*w)))
        d=pd.DataFrame(dict(Y=y,A=a,W=w,wt=1.0+(np.arange(n)%3)*(wt=="varied")))
        e=pd.concat([d,d.iloc[:60].assign(wt=0.0)],ignore_index=True)
        u,v=(TMLE(outcome_learner=lr,treatment_learner=lr,n_folds=5,targeting_scheme=scheme,stopping=rule,targeting=tg,random_state=1,simultaneous=False).fit(x,outcome="Y",treatment="A",covariates=["W"],weights="wt").single() for x in (d,e))
        out.append(abs(u.estimates["ate"].psi-v.estimates["ate"].psi)/u.estimates["ate"].std_error)
    return "%.1e max, %.1e median"%(max(out),np.median(out))
for scheme in sys.argv[1:]:
    for rule in ("relative","scaled_var","sample_size"):
        for wt in ("equal","varied"): print(scheme,rule,wt,run(rule,wt,scheme),flush=True)
