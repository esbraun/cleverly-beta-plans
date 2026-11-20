import numpy as np, pandas as pd, time
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
n=100000; rng=np.random.default_rng(1)
w=rng.normal(size=(n,3)); a=rng.binomial(1,expit(w[:,0]*.3)); y=rng.binomial(1,expit(-.5+.4*a+.3*w[:,0]))
f=pd.DataFrame(dict(Y=y,A=a,W0=w[:,0],W1=w[:,1],W2=w[:,2]))
st=CausalStudy(f, design=PointTreatment(outcome="Y",treatment="A",adjustment=("W0","W1","W2")))
t=time.perf_counter(); r=st.identify(ATE()).estimate(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), n_folds=2, random_state=1); print("fit", time.perf_counter()-t)
print(list(r.estimates), r.simultaneous is not None)
t=time.perf_counter(); out=r.diagnostics.refute(tests=["placebo"], n_replicates=2); print("refute 2 placebo", time.perf_counter()-t)
