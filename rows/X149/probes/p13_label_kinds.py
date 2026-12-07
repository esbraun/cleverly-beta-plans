"""X149 probe 13 (C5): band and bootstrap labels against the kinds their support rows license.

The X145 fuzz run read `supported` estimates under `simultaneous=True` and `n_bootstrap=20` on
T02.binary. This refits an iid and a clustered TMLE and prints each interval kind's label beside the
row's kinds. Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly._support import registered_rows
from cleverly.estimators import TMLE

warnings.simplefilter("ignore")
kinds = {row.id: sorted(row.kinds) for row in registered_rows()}
rng = np.random.default_rng(13)
n = 600
w = rng.normal(size=n)
a = rng.binomial(1, expit(0.4 * w))
y = rng.binomial(1, expit(-0.3 + 0.6 * a + 0.5 * w)).astype(float)
f = pd.DataFrame({"Y": y, "A": a, "W": w, "cl": rng.integers(0, 60, n)})
for label, extra in (("iid", {}), ("clustered", {"id": "cl"})):
    r = TMLE(
        outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=0, n_bootstrap=20
    ).fit(f, outcome="Y", treatment="A", covariates=["W"], **extra).single()
    e = r.estimates["ate"]
    row = e.support.row
    print(f"{label}: wald {e.support.label} (row {row}, kinds {kinds.get(row)}); "
          f"band {r.simultaneous.support.label} (row {r.simultaneous.support.row}); "
          f"bootstrap {e.bootstrap.support.label}")
