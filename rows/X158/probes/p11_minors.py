"""X158-F4 and F5 repros: short summary band note on a stratified curve; tuning() redirect."""
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE

rng = np.random.default_rng(1); n = 1500
w = rng.normal(size=n); v = rng.integers(0, 2, n)
a = np.clip(2.5 + 0.8 * w + 0.3 * v + rng.normal(size=n), -1.0, 6.0)
y = rng.binomial(1, 1 / (1 + np.exp(-(0.6 * np.sin(a) + 0.5 * w))))
frame = pd.DataFrame({"W": w, "V": v.astype(str), "A": a, "Y": y})
curve = DoseResponse(doses=[1.5, 2.5, 3.5], bandwidths=[1.0], support=(0.5, 4.5))
est = DoseResponseTMLE(curve, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                       density_bins=8, random_state=0)
r = est.fit(frame, outcome="Y", treatment="A", covariates=["W", "V"], strata=["V"])
print("band label:", r.band.support.label)
print("pair labels:", sorted({r[k].support.label for k in r}))
short = r.summary()
print(short)
print("short summary names band experimental:", "experimental" in str(short).split("[2]")[-1])
try:
    r.diagnostics.tuning()
except Exception as x:
    print("tuning():", type(x).__name__, x, "| alternative:", getattr(x, "alternative", None))
