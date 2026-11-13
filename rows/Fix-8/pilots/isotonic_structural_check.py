# Fix-8 Part G check (2026-11-13): the unit-test witness sample (make_point_survival n=400, five horizons, hazard_scale {3: 0.05}) binds structurally. Seed 36 moves a1@2 and a1@3 by 6.4e-3 SE at lbfgs tol 1e-4 and at 1e-12 alike; seeds 1-5 do not bind.
import sys, warnings, numpy as np; warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle-partG/src")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import LTMLE
COLUMNS = {"outcome": [f"Y{k}" for k in range(1, 6)], "treatment": "A", "baseline": ["W1", "W2"], "censoring": [f"C{k}" for k in range(1, 6)]}
for tol in (1e-4, 1e-12):
    for seed in (36, 1, 2, 3, 4, 5):
        L = lambda: LogisticRegression(max_iter=100000, tol=tol)
        fr, _ = make_point_survival(n=400, seed=seed, layout="wide", hazard_scale={3: 0.05})
        r = LTMLE({"a1": 1, "a0": 0}, n_folds=1, random_state=0, isotonic=True, outcome_learner=L(), pseudo_learner=LinearRegression(), treatment_learner=L(), censoring_learner=L()).fit(fr, **COLUMNS)
        out = []
        for rg, _c, h, b, a in r.isotonic_moves:
            se = r[f"risk_regimen[{rg} @ t={h}]"].plugin_std_error
            out.append(f"{rg}@{h}:{abs(a-b)/se:.2e}SE")
        print(tol, seed, out)
