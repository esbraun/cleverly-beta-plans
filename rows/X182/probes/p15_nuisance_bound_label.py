"""X182 probe 15 (X182-F7 repro): does a nuisance_bound far inside the range of the
missingness probability move the support label of a missing-outcome fit?
Run from a cleverly-tmle checkout: PYTHONPATH=. .venv/bin/python <this file>
"""
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE

warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n = 2000
w = rng.normal(size=n)
a = rng.binomial(1, expit(0.5 * w))
y = rng.binomial(1, expit(0.5 * a + w)).astype(float)
observed = rng.binomial(1, expit(1.0 + 1.5 * w))  # P(observed) spans about (0.05, 0.99)
frame = pd.DataFrame({"W": w, "A": a, "Y": np.where(observed == 1, y, np.nan), "D": observed})
print("share of P(observed) below 0.3:", np.mean(expit(1.0 + 1.5 * w) < 0.3).round(3))
for bound in (0.01, 0.1, 0.3):
    for cross_fit in (False, True):
        glm = LogisticRegression(C=np.inf, max_iter=1000)
        r = TMLE(
            outcome_learner=glm, treatment_learner=glm, missingness_learner=glm,
            nuisance_bound=bound, cross_fit=cross_fit, random_state=0, estimands=("ate",),
        ).fit(frame, outcome="Y", treatment="A", delta="D").single()
        e = r.estimates["ate"]
        print(f"nuisance_bound={bound} cross_fit={cross_fit} ate={e.psi:.4f} "
              f"label={e.support.label} row={e.support.row}")
