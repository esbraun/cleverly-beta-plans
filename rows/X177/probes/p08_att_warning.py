"""X177 probe 08: does an ATT-only fit warn when its own (conditional) bound caps over 5%?"""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE

rng = np.random.default_rng(11)
n = 20000
w = rng.normal(size=n)
for est in (("att",), ("atc",), ("ate",)):
    g = 1 / (1 + np.exp(-(-1.0 + 2.2 * w)))
    a = (rng.random(n) < g).astype(float)
    f = pd.DataFrame({"W": w, "A": a, "Y": a + w + rng.normal(size=n)})
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        r = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), estimands=est,
                 q_bounds=(-30.0, 30.0), random_state=0).fit(f, outcome="Y", treatment="A").single()
    gh = r.nuisance.propensity.arm(1.0)
    sh = {nm: round(float(((gh < lo) | (gh > hi)).mean()), 4) for nm, (lo, hi) in (("g_bounds", r.config.g_bounds), ("conditional", r.config.g_bounds_conditional))}
    pw = [str(x.message)[:80] for x in caught if type(x.message).__name__ == "PositivityWarning"]
    print(est, "shares outside", sh, "PositivityWarning:", pw or "none", "label:", {k: getattr(v, 'support', None) for k, v in r.estimates.items()})
