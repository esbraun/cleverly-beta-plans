"""An odds tilt with a declared mechanism beside a fitted policy in one regimen raises.

Run from a cleverly-tmle checkout: python tilt_and_fitted_policy.py
"""

import traceback
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.interventions import FittedPolicy, Incremental, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen

warnings.simplefilter("ignore")
rng = np.random.default_rng(3)
n = 400
w = rng.normal(size=n)
a1, a2 = rng.integers(0, 2, n), rng.integers(0, 2, n)
frame = pd.DataFrame({"W": w, "A1": a1, "A2": a2, "P": 0.5, "Y": a1 + a2 + w + rng.normal(size=n)})
one = ModifiedPolicy("one", apply=lambda a, h: np.ones(len(a)), policy_kind="known")
fitted = FittedPolicy("rule", fit=lambda rows: one, target="fold_average")
cases = {
    "tilt, then static": (Incremental(2.0), 1),
    "static, then fitted": (1, fitted),
    "tilt, then fitted": (Incremental(2.0), fitted),
}
for name, nodes in cases.items():
    try:
        result = LTMLE(
            [DynamicRegimen("p", nodes)],
            outcome_learner=LinearRegression(),
            pseudo_learner=LinearRegression(),
            treatment_learner=LogisticRegression(),
            q_bounds=(-9.0, 9.0),
            n_folds=5,
            random_state=0,
        ).fit(
            frame,
            outcome="Y",
            treatment=["A1", "A2"],
            baseline=["W"],
            treatment_probabilities={"A1": {0: "P", 1: "P"}, "A2": {0: "P", 1: "P"}},
        )
        print(name, [round(e.psi, 3) for e in result.estimates.values()])
    except Exception as error:
        print(name, type(error).__name__, str(error)[:120])
        for f in traceback.extract_tb(error.__traceback__)[-14:]:
            if "cleverly" in f.filename: print("   ", f.filename.split("cleverly/")[-1], f.lineno, f.name)
