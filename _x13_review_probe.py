import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.longitudinal import LTMLE

assert "beta-x13" in cleverly.__file__, cleverly.__file__

rng = np.random.default_rng(0)
n = 400
W = rng.integers(0, 2, n)
A = rng.binomial(1, 0.3 + 0.4 * W)
frame = pd.DataFrame({"W": W})
alive = np.ones(n, bool)
obs = np.ones(n, bool)
for k in (1, 2, 3):
    instudy = alive & obs
    frame[f"A{k}"] = np.where(instudy, A, np.nan)
    # node-1 censoring structurally absent (integer grid: C >= 1 always)
    c = np.ones(n) if k == 1 else rng.binomial(1, 0.9, n)
    obs = obs & (c == 1)
    frame[f"C{k}"] = np.where(instudy, c, np.nan)
    y = rng.binomial(1, 0.15 + 0.1 * A, n)
    frame[f"Y{k}"] = np.where(alive & obs, y, np.nan)
    alive = alive & obs & (y == 0)
for k in (1, 2, 3):
    frame.loc[frame[f"Y{k}"].isna(), f"Y{k}"] = np.nan
mode = sys.argv[1] if len(sys.argv) > 1 else "fit"
try:
    result = LTMLE(
        {"t": 1, "c": 0},
        n_folds=1,
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
    ).fit(
        frame,
        outcome=["Y1", "Y2", "Y3"],
        treatment=["A1", "A2", "A3"],
        baseline=["W"],
        censoring=["C1", "C2", "C3"],
    )
    print(result.summary() if hasattr(result, "summary") else result)
except Exception as error:  # noqa: BLE001
    print("RAISED", type(error).__name__, str(error)[:600])
