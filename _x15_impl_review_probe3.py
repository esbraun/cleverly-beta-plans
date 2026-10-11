"""X15 implementation review probe 3: LTMLE declared structural zero on the assigned arm.

A SMART whose responders (L1 = 1) continue their first-stage arm with certainty.  The
static regimen (1, 0) is then unsupported for responders: P(A2 = 0 | L1 = 1, A1 = 1) = 0.
The declared mechanism says so.  Does the fit refuse, or return a plug-in that extrapolates?
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.longitudinal import LTMLE

warnings.simplefilter("default")

rng = np.random.default_rng(5)
n = 3000
l0 = rng.binomial(1, 0.5, n).astype(float)
a1 = rng.binomial(1, 0.5, n).astype(float)
l1 = rng.binomial(1, expit(-0.3 + 0.8 * a1 + 0.5 * l0)).astype(float)
# responders keep A1 with certainty; non-responders re-randomize at 0.5
p2 = np.where(l1 == 1, a1, 0.5)
a2 = rng.binomial(1, p2).astype(float)
y = rng.binomial(1, expit(-0.5 + 0.6 * a1 + 0.7 * a2 + 0.9 * l1 - 1.2 * a2 * l1 + 0.3 * l0)).astype(float)
frame = pd.DataFrame(
    {"L0": l0, "A1": a1, "L1": l1, "A2": a2, "Y": y, "g1_0": 0.5, "g1_1": 0.5, "g2_0": 1 - p2, "g2_1": p2}
)
cols = {"outcome": "Y", "treatment": ["A1", "A2"], "baseline": ["L0"], "time_varying": [[], ["L1"]]}
regimens = {"always": 1, "early": (1, 0)}
print("responders with A1=1 (assigned A2=0 has declared prob 0):", int(((l1 == 1) & (a1 == 1)).sum()))

for label, extra in (
    ("known", {"treatment_probabilities": {"A1": {0.0: "g1_0", 1.0: "g1_1"}, "A2": {0.0: "g2_0", 1.0: "g2_1"}}}),
    ("estimated", {}),
):
    print("---", label)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            res = LTMLE(
                regimens,
                n_folds=1,
                random_state=0,
                outcome_learner=LogisticRegression(max_iter=1000),
                pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
            ).fit(frame, **cols, **extra)
            for name in res:
                print(name, res[name].psi, res[name].std_error)
        except Exception as exc:  # noqa: BLE001
            print("RAISED", type(exc).__name__, str(exc)[:400])
        for w in caught:
            print("WARN", str(w.message)[:300])
