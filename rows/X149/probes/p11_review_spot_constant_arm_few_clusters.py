import warnings, numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
warnings.simplefilter("ignore")
rng=np.random.default_rng(1); n=2000
w=rng.normal(size=n); a=rng.binomial(1,expit(.3*w)); y=rng.binomial(1,expit(-.2+.5*a+.4*w)).astype(float)
for J,cf in ((2,False),(12,True),(60,True),(60,False)):
    cl=np.repeat(np.arange(J), n//J+1)[:n]
    r=TMLE(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=cf,random_state=0).fit(pd.DataFrame({"Y":y,"A":a,"W1":w,"cl":cl}),outcome="Y",treatment="A",covariates=["W1"],id="cl").single()
    e=r.estimates["ate"]
    try: ci=e.ci
    except Exception as ex: ci=type(ex).__name__
    print(J,cf,e.inference,e.reference_df,ci,e.support.label,e.support.reason[:110])
