import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
def one(seed,n=1000,g=.3,r=.1,V=10,**kw):
    rng=np.random.default_rng([77,seed]);w=rng.binomial(1,.5,n);a=rng.binomial(1,g,n);y=rng.binomial(1,r,n)
    f=pd.DataFrame(dict(Y=y,A=a,W=w))
    fit=TMLE(outcome_learner=LR(C=1e6),treatment_learner=LR(C=1e6),n_folds=V,simultaneous=False,random_state=0,estimands=("ey1","ey0","ate","ey_obs","par","paf"),**kw).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
    return fit
import sys
for g,r,n in ((.3,.1,1000),(.1,.1,2000),(.3,.05,2000)):
  for lab,kw in (("cross-fit",{}),("fold-evaluated",dict(cv_evaluation=True))):
    out=[]
    for s in range(8):
        try: fit=one(s,n,g,r,**kw)
        except Exception as e: print(lab,type(e).__name__,str(e)[:300]);break
        out.append([x for k in ("par","paf","ate") for x in (np.sqrt(1+fit[k]._added/fit[k].variance),)])
    if out: print(g,r,n,lab,"SE factor par,paf,rd",np.round(np.mean(out,0),3),fit["par"].support.label,fit["par"]._contrast is not None)
