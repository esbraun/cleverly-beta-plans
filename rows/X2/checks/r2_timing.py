import warnings, time; warnings.filterwarnings("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.data.causal_data import CausalData
from cleverly.estimators.tmle import TMLE
rng=np.random.default_rng(0)
for n in (600,2520):
    W=rng.normal(size=(n,4)); A=rng.binomial(1,0.5,n); Y=W[:,0]+A+rng.normal(size=n); w=rng.uniform(.5,2,n); w[: n//2]=0
    cl=np.repeat(np.arange(n//20),20)
    est=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False)
    est.fit(CausalData.from_arrays(Y,A,W,weights=w,id=cl))
    t=time.perf_counter(); k=10
    for _ in range(k): est.fit(CausalData.from_arrays(Y,A,W,weights=w,id=cl)).single()
    print(n, "s per in-sample GLM fit incl. data build:", round((time.perf_counter()-t)/k,3))
