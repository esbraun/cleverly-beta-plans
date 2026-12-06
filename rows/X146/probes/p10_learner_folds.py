"""X146 probe 10: learner_folds below 2 (X146-F5).

Run: python -I p10_learner_folds.py
"""

import warnings

import numpy as np
import pandas as pd

from cleverly import ATE, CausalStudy, PointTreatment

warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n = 400
f = pd.DataFrame({"W1": rng.normal(size=n), "A": rng.binomial(1, 0.5, n), "Y": rng.binomial(1, 0.5, n)})
e = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1",))).identify(ATE(reference=0))
for lf in (1, 0):
    try:
        print("planned_fits", lf, e.planned_fits(n_folds=2, learner_folds=lf, random_state=1).total_candidate_fits)
    except Exception as x:  # noqa: BLE001
        print("planned_fits", lf, type(x).__name__, str(x)[:200])
    try:
        print("estimate", lf, e.estimate(n_folds=2, learner_folds=lf, random_state=1)["ate"].psi)
    except Exception as x:  # noqa: BLE001
        print("estimate", lf, type(x).__name__, str(x)[:200])
