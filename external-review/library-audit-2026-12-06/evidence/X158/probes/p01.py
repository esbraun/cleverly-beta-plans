import warnings, time, numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
rng = np.random.default_rng(0); n = 800
w = rng.normal(size=n); a = np.clip(2.5 + 0.8 * w + rng.normal(size=n), -1.0, 6.0)
y = rng.binomial(1, 1 / (1 + np.exp(-(0.6 * np.sin(a) + 0.5 * w))))
frame = pd.DataFrame({"W": w, "A": a, "Y": y}); f0 = frame.copy()
curve = DoseResponse(doses=[1.0, 2.5, 4.0], bandwidths=[0.8, 1.2], support=(0.5, 4.5))
est = DoseResponseTMLE(curve, outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=50),
    treatment_learner=LogisticRegression(), density_bins=10, random_state=0)
with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter("always")
    t=time.time(); r = est.fit(frame, outcome="Y", treatment="A", covariates=["W"]); print("fit s", time.time()-t)
for x in ws: print("WARN", x.category.__name__, str(x.message)[:200])
print("frame unchanged", frame.equals(f0))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(r.to_frame())
print(r)
print(r.summary())
print("band", r.band.support.label if hasattr(r,'band') else None)
for k in r: print(k, r[k].support.label, r[k].psi if hasattr(r[k],'psi') else r[k])
print("warnings attr", r.warnings)
print(dir(r))
