import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import TMLE
from collections import Counter
c=Counter()
for i in range(600):
 r=np.random.default_rng([411,i]); n=1000
 x=r.normal(size=n); a=r.binomial(1,.5,n); y=r.lognormal(0,2.5,n)
 d=pd.DataFrame(dict(A=a,Y=y,X=x))
 with warnings.catch_warnings(record=True) as w:
  warnings.simplefilter("always")
  fit=TMLE(estimands=("ey1",),cross_fit=False,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf),random_state=11).fit(d,outcome="Y",treatment="A",covariates=["X"]).single()
  e=next(v for k,v in fit.estimates.items() if k.startswith("ey1"))
  if i==0: print(e.support, e.ci,[(z.category.__name__,str(z.message)[:100]) for z in w],flush=True)
  c[e.support.label,tuple(sorted(set(z.category.__name__ for z in w))),bool(e.ci[0]<=np.exp(3.125)<=e.ci[1])]+=1
print(c)
