"""A jackknife fit whose bound withholds the later risks, with and without restricted means."""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE

rng = np.random.default_rng(1); n = 1000
w = rng.integers(0, 2, n).astype(float); d = {"W": w}; on, before = np.ones(n, bool), np.zeros(n)
for k in (1, 2, 3):
    p = 1 / (1 + np.exp(.2 - .4 * w)) if k == 1 else np.where(before == 1, .8, .15)
    a = (rng.random(n) < p).astype(float); y = (rng.random(n) < .1 + .05 * w).astype(float)
    d[f"A{k}"] = np.where(on, a, np.nan); d[f"Y{k}"] = np.where(on, y, np.nan); on, before = on & (y == 0), a
d = pd.DataFrame(d).assign(id=np.arange(n) % 60)
log = LogisticRegression(C=np.inf, max_iter=1000)
for variance in ("influence_curve", "jackknife"):
    for horizons in ((), (3,)):
        fit = LTMLE({"always": 1, "never": 0}, reference="never", horizons=[1, 2, 3], cluster_variance=variance,
                    restricted_horizons=horizons, g_bounds=(.35, 1.), n_folds=1, random_state=0, simultaneous=False,
                    outcome_learner=log, treatment_learner=log, pseudo_learner=LinearRegression())
        try:
            r = fit.fit(d, outcome=["Y1", "Y2", "Y3"], treatment=["A1", "A2", "A3"], baseline=["W"], id="id")
            print(variance, horizons, {k: v.inference for k, v in r.estimates.items() if "always @" in k})
            r.contrast(lambda x: x[0] - x[1], ["risk_regimen[always @ t=2]", "risk_regimen[always @ t=1]"]); print("   contrast fits")
        except Exception as e: print(variance, horizons, "RAISED", type(e).__name__, str(e)[:230])
