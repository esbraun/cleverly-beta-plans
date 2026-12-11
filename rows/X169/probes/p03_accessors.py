"""X169 p03: point-only accessors raise CapabilityError; ratio(view="survival") returns a point.

Run from the cleverly-tmle checkout (pinned 4b50873d) with OMP_NUM_THREADS=1.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.longitudinal import LongitudinalData, SurvivalCTMLE

rng = np.random.default_rng(0)
n = 300
w1, w2 = rng.normal(size=n), rng.normal(size=n)
a = rng.binomial(1, 1 / (1 + np.exp(-0.5 * w1)))
ev = rng.binomial(1, 1 / (1 + np.exp(0.5 - 0.6 * w1 + 0.5 * a)))
t = np.where(ev == 1, rng.integers(1, 3, size=n), 2).astype(float)
f = pd.DataFrame({"time": t, "event": ev, "A": a, "W1": w1, "W2": w2})
d = LongitudinalData.from_time_to_event(f, time="time", event="event", treatment="A", baseline=["W1", "W2"])
r = SurvivalCTMLE(
    {"a1": 1, "a0": 0}, reference="a0", outcome_learner=LogisticRegression(), selection_folds=3, random_state=0
).fit(d)
for k in r:
    for att in ("std_error", "ci", "pvalue"):
        try:
            v = getattr(r[k], att)
            v = v() if callable(v) else v
            print(k, att, "NO RAISE", v)
        except Exception as e:  # noqa: BLE001
            print(k, att, type(e).__name__)
print(r.ratio("risk_regimen[a1 @ t=1]", "risk_regimen[a0 @ t=1]", view="survival"))
