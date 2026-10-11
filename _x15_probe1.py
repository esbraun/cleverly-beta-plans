import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

warnings.simplefilter("ignore")
from cleverly.estimators import DRTMLE, TMLE  # noqa: E402
from cleverly.interventions import Incremental  # noqa: E402

import importlib.util, sys  # noqa: E402

spec = importlib.util.spec_from_file_location("bitid_frame", "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x15_bitid.py")

rng = np.random.default_rng(7)
n = 2000
w1 = rng.normal(size=n)
w2 = rng.binomial(1, 0.5, size=n).astype(float)
w3 = rng.uniform(-1, 1, size=n)
g = np.where(w2 == 1, 0.7, 0.25)
a = rng.binomial(1, g).astype(float)
eta = -0.5 + 0.8 * a + 0.9 * w1 - 0.6 * w1**2 + 0.5 * w2 + 0.8 * a * w2 + 0.7 * a * w3
y = rng.binomial(1, 1 / (1 + np.exp(-eta))).astype(float)
import pandas as pd  # noqa: E402

frame = pd.DataFrame({"W1": w1, "W2": w2, "W3": w3, "A": a, "Y": y, "p1": g, "p0": 1 - g})
roles = {"outcome": "Y", "treatment": "A"}
base = dict(
    outcome_learner=LogisticRegression(max_iter=1000),
    treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
    random_state=1,
    simultaneous=False,
)
known = TMLE(**base).fit(frame, treatment_probabilities={1.0: "p1", 0.0: "p0"}, **roles).single()
print(known.data.covariate_names, known.config.treatment_mechanism, known.nuisance.treatment_mechanism)
print(known.summary() if False else "")
for name, e in known.estimates.items():
    print(name, round(e.psi, 5), round(e.std_error, 5))
arr = TMLE(**base).fit(frame, treatment_probabilities=g, covariates=["W1", "W2", "W3"], **roles).single()
print("array==columns", all(arr.estimates[k].psi == known.estimates[k].psi for k in known.estimates))
inc = TMLE(incremental=[Incremental(2.0)], **base).fit(frame, treatment_probabilities=g, covariates=["W1", "W2", "W3"], **roles).single()
for name, e in inc.estimates.items():
    print(name, round(e.psi, 5), round(e.std_error, 5))
dr = DRTMLE(reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LogisticRegression(max_iter=1000), estimands=("ey0", "ey1", "ate"), **base).fit(frame, treatment_probabilities={1.0: "p1", 0.0: "p0"}, **roles).single()
for name, e in dr.estimates.items():
    print("dr", name, round(e.psi, 5), round(e.std_error, 5))
boot = TMLE(**{**base, "n_bootstrap": 20}, estimands=("ate",)).fit(frame, treatment_probabilities={1.0: "p1", 0.0: "p0"}, **roles).single()
print("boot", boot.estimates["ate"].psi, boot.bootstrap is not None)
try:
    TMLE(**{**base, "g_bounds": 0.3}).fit(frame, treatment_probabilities=g, covariates=["W1", "W2", "W3"], **roles)
except Exception as e:
    print(type(e).__name__, e)
