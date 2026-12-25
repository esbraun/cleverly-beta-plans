import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.estimators import TMLE
rng=np.random.default_rng(0);n=2000
W=rng.normal(size=n);A=rng.binomial(1,1/(1+np.exp(-W)));
class Bad(Lin):
    def predict(self,X): return super().predict(X)*.2
for c0 in (0.,5.,None):
  for binary in (False,True):
    y1=rng.binomial(1,1/(1+np.exp(-W))) if binary else rng.gamma(2,2.5,n)*(1+(W>0)); y0=rng.binomial(1,.4,n) if c0 is None and binary else (rng.gamma(2,2.5,n) if c0 is None else (0. if binary else c0))
    Y=np.where(A==1,y1,y0)
    r=TMLE(outcome_learner=Log() if binary else Bad(),treatment_learner=Log(),random_state=1,estimands=("ey1","ey0","ate"),max_iter=1,**({} if binary else dict(q_bounds=(0,200)))).fit(pd.DataFrame(dict(W=W,A=A,Y=Y)),outcome="Y",treatment="A",covariates=["W"]).single()
    print(c0,"binary" if binary else "cost",{k:(e.inference,e.support.label,e.support.reason[:70]) for k,e in r.estimates.items()})
