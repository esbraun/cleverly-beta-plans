"""X13 impl review probe 3: a continuous dose held over survival nodes, with an MTP."""

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.interventions import Shift
from cleverly.longitudinal import LTMLE, LongitudinalData

assert "beta-x13" in cleverly.__file__, cleverly.__file__
warnings.simplefilter("ignore")

rng = np.random.default_rng(5)
n = 1500
w = rng.integers(0, 2, n).astype(float)
d = rng.normal(1.0 + 0.5 * w, 1.0)
frame = pd.DataFrame({"W": w, "D": d})
alive = np.ones(n, bool)
obs = np.ones(n, bool)
for k in (1, 2, 3):
    in_study = alive & obs
    stay = np.ones(n) if k == 1 else (rng.random(n) > 0.08).astype(float)
    obs = obs & (stay == 1)
    frame[f"C{k}"] = np.where(in_study, stay, np.nan)
    p = 1 / (1 + np.exp(-(-2.0 + 0.3 * d + 0.4 * w)))
    y = (rng.random(n) < p).astype(float)
    frame[f"Y{k}"] = np.where(alive & obs, y, np.nan)
    alive = alive & obs & (y == 0)

for label, kw in [
    ("held", dict(treatment="D", continuous_treatment=["D"])),
    ("copied", None),
]:
    try:
        if kw is None:
            f = frame.copy()
            for k in (1, 2, 3):
                # copies present while in study
                present = ~f[f"C{k}"].isna()
                f[f"D{k}"] = np.where(present, f["D"], np.nan)
            res = LTMLE(
                {"shift": Shift(0.5, cap=None) if False else None},
            )
        else:
            res = LTMLE(
                {"up": Shift(0.5, cap=None)},
                n_folds=1,
                outcome_learner=LogisticRegression(max_iter=1000),
                pseudo_learner=LinearRegression(),
                treatment_learner=LinearRegression(),
                censoring_learner=LogisticRegression(max_iter=1000),
            ).fit(
                frame,
                outcome=["Y1", "Y2", "Y3"],
                baseline=["W"],
                censoring=["C1", "C2", "C3"],
                **kw,
            )
            print(label, "OK", {k: round(v.psi, 4) for k, v in res.estimates.items()})
            print(res.summary()[:1500])
    except Exception as error:  # noqa: BLE001
        print(label, "RAISED", type(error).__name__, str(error)[:500])
