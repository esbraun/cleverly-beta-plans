import warnings,sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import Folds
from cleverly.msm import MSM
warnings.simplefilter("ignore")
lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-10)
L=np.r_[np.arange(240)%5,np.repeat([0,1],[50,10])]
TMLE._folds=lambda self,data,seed=None: Folds(L[:data.n],5)
for rule in ("relative","scaled_var","sample_size"):
  for tg in ("iterative","one_step"):
   for sch in ("pooled","fold"):
    for i in (1,2):
        r=np.random.default_rng([77,i]); n=240
        w=r.normal(size=n); a=r.binomial(1,1/(1+np.exp(-1.2*w)))
        y=r.binomial(1,1/(1+np.exp(-.5+a*.6+w+.8*a*w*w)))
        d=pd.DataFrame(dict(Y=y,A=a,W=w,wt=1.0))
        e=pd.concat([d,d.iloc[:60].assign(wt=0.0)],ignore_index=True)
        fs=[TMLE(outcome_learner=lr,treatment_learner=lr,n_folds=5,targeting_scheme=sch,stopping=rule,targeting=tg,random_state=1,simultaneous=False,msm=MSM.linear()).fit(x,outcome="Y",treatment="A",covariates=["W"],weights="wt").single() for x in (d,e)]
        k=list(fs[0].estimates)
        t=[f.fluctuations[list(f.fluctuations)[0]] for f in fs]
        parts=[getattr(x,"folds",None) or getattr(x,"parts",None) for x in t]
        print(rule,tg,sch,i,*["%.1e"%((fs[0].estimates[j].psi-fs[1].estimates[j].psi)/fs[0].estimates[j].std_error) for j in k], t[0].rule_ratio,t[1].rule_ratio,t[0].thresholds,t[1].thresholds,t[0].n_iter,t[1].n_iter)
