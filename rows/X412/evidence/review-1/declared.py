import numpy as np, pandas as pd
from dataclasses import replace
from cleverly.estimators import TMLE
r=np.random.default_rng(412)
n=200
d=pd.DataFrame(dict(X=r.normal(size=n),A=r.integers(2,size=n),Y=r.integers(2,size=n)))
f=TMLE(cross_fit=False,estimands=("ate",),random_state=1).fit(
 d,outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=np.full(n,.5)).single()
s=f.data.subset(r.integers(n,size=n))
b=s.with_treatment(r.integers(2,size=n)).with_outcome(r.integers(2,size=n))
for z in (b,replace(b,known_treatment=s.known_treatment)):
 print(z.known_treatment is not None,round(np.ptp(f.estimator.refit(z).nuisance.propensity.values[:,1]),5))
