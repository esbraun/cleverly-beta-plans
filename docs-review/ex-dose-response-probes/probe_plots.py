"""Which cleverly.plotting functions accept a DoseResponseResult?"""

import warnings

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

from cleverly import plotting
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE

rng = np.random.default_rng(0)
n = 800
w = rng.normal(size=n)
v = (rng.normal(size=n) > 0).astype(float)
a = np.clip(2.5 + 0.8 * w + rng.normal(size=n), -1.0, 6.0)
y = rng.binomial(1, 1 / (1 + np.exp(-(0.6 * np.sin(a) + 0.5 * w))))
frame = pd.DataFrame({"W": w, "V": v, "A": a, "Y": y})
curve = DoseResponse(doses=[1.0, 2.5, 4.0], bandwidths=[0.8, 1.2], support=(0.5, 4.5))
est = DoseResponseTMLE(
    curve,
    outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=50, random_state=0),
    treatment_learner=LogisticRegression(),
    density_bins=10,
    n_replicates=300,
    random_state=0,
)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = est.fit(frame, outcome="Y", treatment="A", covariates=["W", "V"])
    strat = est.fit(frame, outcome="Y", treatment="A", covariates=["W", "V"], strata=["V"])

for name in ("curve", "forest", "influence", "calibration", "learners", "weights", "overlap",
             "balance", "targeting", "bootstrap", "repeats", "zipper", "confounding", "sensitivity"):
    fn = getattr(plotting, name)
    try:
        fig = fn(result)
        print(name, "OK", getattr(fig, "axes", None) is not None)
    except Exception as exc:  # noqa: BLE001
        print(name, type(exc).__name__, str(exc)[:160].replace("\n", " "))
print("strata fit frame columns:", list(strat.to_frame().columns))
print(strat.to_frame()[["stratum", "dose", "estimate", "kish"]].round(3).to_string())
try:
    plotting.curve(strat, by="V=1")
    print("curve by= OK; strata label sample:", sorted({c.stratum for c in strat.pair_support}))
except Exception as exc:  # noqa: BLE001
    print("curve by", type(exc).__name__, exc)
print(strat.assess().summary()[:300])
