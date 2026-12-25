import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly.estimators.iptw as ip
from cleverly.inference.influence import CONSTANT_ARM_CELL_STATUS
from dataclasses import replace
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,.5,n);Y=np.where(A==1,rng.binomial(1,.4,n),0)
orig=ip.AdaptiveIPTW._targets
ip.AdaptiveIPTW._targets=lambda self,*a,**k:{q:replace(e,inference=CONSTANT_ARM_CELL_STATUS) for q,e in orig(self,*a,**k).items()}
r=ip.AdaptiveIPTW(treatment_learner=Log(),reduced_outcome_learner=Lin(),cross_fit=False,random_state=0,simultaneous=False,estimands=["ey1","ey0","ate"]).fit(pd.DataFrame(dict(W=W,V=V,A=A,Y=Y)),outcome="Y",treatment="A",covariates=["W","V"],strata="V",treatment_probabilities=np.full((n,2),.5)).single()
print({q:e.inference for q,e in r.estimates.items()})
