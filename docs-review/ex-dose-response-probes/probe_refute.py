import warnings
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
rng = np.random.default_rng(0); n = 800
w = rng.normal(size=n); a = np.clip(2.5 + 0.8 * w + rng.normal(size=n), -1.0, 6.0)
y = rng.binomial(1, 1 / (1 + np.exp(-(0.6 * np.sin(a) + 0.5 * w))))
frame = pd.DataFrame({"W": w, "A": a, "Y": y})
curve = DoseResponse(doses=[1.0, 2.5, 4.0], bandwidths=[0.8, 1.2], support=(0.5, 4.5))
est = DoseResponseTMLE(curve, outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=50, random_state=0), treatment_learner=LogisticRegression(), density_bins=10, n_replicates=300, random_state=0)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = est.fit(frame, outcome="Y", treatment="A", covariates=["W"])
for name in ("refute", "dummy_outcome", "plasmode"):
    try:
        print(name, getattr(result.diagnostics, name)())
    except Exception as exc:
        print(name, type(exc).__name__, str(exc)[:300])
