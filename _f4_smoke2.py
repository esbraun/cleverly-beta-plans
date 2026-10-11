import numpy as np, pandas as pd, sklearn.linear_model as lm, time
from cleverly.estimators import DRTMLE
from cleverly.validation import score_check
rng = np.random.default_rng(3); n = 600
w1 = rng.normal(size=n); w2 = rng.normal(size=n)
a = rng.integers(0, 2, size=n).astype(float)
pi = 1/(1+np.exp(-(0.2+0.3*a+0.3*w1)))
d = rng.binomial(1, pi).astype(float)
p = 1/(1+np.exp(-(-0.3+0.5*a+0.4*w1-0.2*w2)))
y = rng.binomial(1, p).astype(float); y[d==0]=np.nan
f = pd.DataFrame({"W1":w1,"W2":w2,"A":np.array(["low","mid","high"])[a.astype(int)],"Delta":d,"Y":y})
est = DRTMLE(randomized=True, cross_fit=False,
  outcome_learner=lm.LogisticRegression(max_iter=1000), treatment_learner=lm.LogisticRegression(max_iter=1000),
  missingness_learner=lm.LogisticRegression(max_iter=1000), reduced_outcome_learner=lm.LinearRegression(),
  reduced_treatment_learner=lm.LogisticRegression(max_iter=1000), random_state=0, estimands=("ate","ey1","ey0","rr","or"))
t=time.perf_counter()
r = est.fit(f, outcome="Y", treatment="A", covariates=["W1","W2"], delta="Delta").single()
print(time.perf_counter()-t)
print(r)
print(r.fluctuation if hasattr(r,'fluctuation') else type(r.fluctuations))
print(r.diagnostics.score_equations().passed)
c = r.diagnostics.corrections(); print(c.passed, len(c.rows), c.contract)
print(r.diagnostics.support().summary()[:1500])
print(r.diagnostics.truncation_curve(bounds=[0.05, 0.1]))
print(r.diagnostics.truncation_curve(bounds=[0.05], mechanism=True))
fl = r.repeats[0].fluctuations["mean"]
print(fl.mechanism.propensity.shape, fl.mechanism.epsilon, fl.reduction.observation.epsilon)
print(r.inference_status if hasattr(r, "inference_status") else None)
from cleverly.sensitivity import missingness_tilt
