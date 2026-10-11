"""X23 smoke: composite TMLE and DR-TMLE on a simulated MAR outcome and treatment."""

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.estimators import DRTMLE, TMLE

assert "beta-x23" in cleverly.__file__
warnings.simplefilter("ignore")

rng = np.random.default_rng(1)
n = 3000
W = rng.normal(size=n)
A = (rng.uniform(size=n) < 1 / (1 + np.exp(-0.5 * W))).astype(float)
Y = 1.0 + A + W + rng.normal(size=n)
dA = (rng.uniform(size=n) < 1 / (1 + np.exp(-(1.0 + 0.5 * W + 0.5 * A)))).astype(float)
dY = (rng.uniform(size=n) < 1 / (1 + np.exp(-(1.0 - 0.5 * W + 0.3 * A)))).astype(float)
frame = pd.DataFrame(
    {"Y": np.where(dY == 1, Y, np.nan), "A": np.where(dA == 1, A, np.nan), "W": W, "dA": dA, "dY": dY}
)
kw = dict(
    outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    missingness_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
    random_state=0,
    estimands=["ey0", "ey1", "ate"],
)
roles = dict(outcome="Y", treatment="A", covariates=["W"], delta="dY", treatment_delta="dA")
for label, est in [
    ("tmle", TMLE(**kw)),
    ("drtmle", DRTMLE(**kw)),
    ("drtmle_Q", DRTMLE(guard=("Q",), **kw)),
    ("drtmle_g", DRTMLE(guard=("g",), **kw)),
    ("drtmle_biv", DRTMLE(reduction="bivariate", **kw)),
    ("drtmle_empty", DRTMLE(guard=(), **kw)),
]:
    res = est.fit(frame, **roles).single()
    print(label, res.extra["missing_data"], {k: round(v.psi, 4) for k, v in res.estimates.items()},
          {k: round(v.std_error, 4) for k, v in res.estimates.items()})
# observational delta only, DRTMLE composite
roles2 = dict(outcome="Y", treatment="A", covariates=["W"], delta="dY")
f2 = frame.assign(A=A)
for label, est in [("tmle_mo", TMLE(**kw)), ("drtmle_obs", DRTMLE(**kw))]:
    res = est.fit(f2, **roles2).single()
    print(label, res.extra["missing_data"], {k: round(v.psi, 4) for k, v in res.estimates.items()})
print("truth ey0 1.0 ey1 2.0 ate 1.0")
