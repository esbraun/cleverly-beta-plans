import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE, DRTMLE
rng=np.random.default_rng(2); n=1500
W1=rng.normal(size=n); W2=rng.normal(size=n)
A=(rng.random(n)<1/(1+np.exp(-(-0.5+0.8*W1+0.6*W1*W2)))).astype(float)
Y=(rng.random(n)<1/(1+np.exp(-(0.5*A+W1-0.3+0.5*W2**2)))).astype(float)
f=pd.DataFrame(dict(W1=W1,W2=W2,A=A,Y=Y))
kw=dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=3, estimands=["ate"])
t=TMLE(**kw).fit(f,treatment="A",outcome="Y",covariates=["W1","W2"])
from sklearn.linear_model import LinearRegression
d=DRTMLE(**kw, reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression()).fit(f,treatment="A",outcome="Y",covariates=["W1","W2"])
first=lambda r: list(r.results.values())[0] if hasattr(r,"results") else r
t,d=first(t),first(d)
print("guard",getattr(d.config,"guard",None), type(d.nuisance.propensity).__name__)
print("max |g_TMLE - g_DRTMLE stored|", np.abs(t.nuisance.propensity.values-d.nuisance.propensity.values).max())
import inspect
print([k for k in dir(d) if "mechan" in k.lower() or "fluct" in k.lower() or "reduced" in k.lower()][:20])
