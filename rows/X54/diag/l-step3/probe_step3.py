"""X54 (l) step-3 probes (plan 1.1 rows marked "probe in step 3"), on cleverly-tmle main.

Run from the cleverly-tmle root (main 4c88b248f) with PYTHONPATH=src:. ; one process. Pass "point" to
stop after the point fits (seconds); the LTMLE density-route fits take about 8 CPU-min.
Each line: fit, option, then each estimate's status, floor and floor reason, or the refusal.
"""
import warnings
warnings.simplefilter("ignore")
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import ModifiedPolicy, Piece, Shift
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.msm import MSM

J, M = 8, 40


def show(tag, fn):
    try:
        res = fn()
        if not hasattr(res, "estimates"):
            res = res.single()
        floors = getattr(res, "estimand_floors", {}) or {}
        reasons = getattr(res, "estimand_floor_reasons", {}) or {}
        for name, est in res.estimates.items():
            print(f"{tag:34s} {name:40s} {est.inference:30s} floor={floors.get(name)} reason={reasons.get(name)}")
    except Exception as e:
        print(f"{tag:34s} REFUSED {type(e).__name__}: {str(e)[:240]}")


rng = np.random.default_rng(11)
n = J * M
cl = np.repeat(np.arange(J), M).astype(float)
u = rng.normal(0, 0.5, J)[cl.astype(int)]
W1, W2 = rng.normal(size=n), rng.normal(size=n)
A = 0.5 * W1 + u + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + 0.4 * W1 - 0.2 * W2 + u)))).astype(float)
point = pd.DataFrame(dict(W1=W1, W2=W2, A=A, Y=Y, cluster=cl))

up = Shift(0.5, cap=None)
# "up off zero": doses above 0 move up by 0.25 (an invertible piece, Jacobian 1)
mp = ModifiedPolicy("up", pieces=(
    Piece(-np.inf, 0.0, closed="right"),
    Piece(0.0, np.inf, lambda a, h: np.asarray(a, float) + 0.25, lambda b, h: np.asarray(b, float) - 0.25,
          lambda b, h: np.ones_like(np.asarray(b, float)), closed="right"),
), policy_kind="known")
for route in ("classifier", "density"):
    for cross_fit in (False, True):
        extra = dict(density_bins=10) if route == "density" else {}
        show(f"point {route} xfit={cross_fit}", lambda: TMLE(
            estimands=None, policies=[up, mp], ratio=route, cross_fit=cross_fit,
            n_folds=4 if cross_fit else 2, outcome_learner=GLM(),
            treatment_learner=LogisticRegression(C=1e6, max_iter=5000) if route == "classifier" else None,
            simultaneous=False, random_state=0, **extra,
        ).fit(point, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster", treatment_kind="continuous"))

import sys
if "point" in sys.argv: sys.exit()
# LTMLE: two continuous nodes
L2 = 0.3 * A + rng.normal(size=n)
A2 = 0.4 * L2 + u + rng.normal(size=n)
YL = (rng.random(n) < 1 / (1 + np.exp(-(0.2 * A + 0.3 * A2 + 0.3 * L2 + u)))).astype(float)
panel = pd.DataFrame(dict(W1=W1, W2=W2, A1=A, L2=L2, A2=A2, Y=YL, id=cl))
nodes = dict(treatment=["A1", "A2"], continuous_treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
natural = DynamicRegimen("natural", (Shift(0.0, cap=None), Shift(0.0, cap=None)))
shift = DynamicRegimen("shift", (Shift(0.5, cap=None), Shift(0.5, cap=None)))
half = DynamicRegimen("half", (mp, mp))
for n_folds in (1, 4):
    for route in ("classifier", "density"):
        extra = dict(density_bins=10) if route == "density" else {}
        show(f"ltmle {route} folds={n_folds}", lambda: LTMLE(
            {"natural": natural, "shift": shift, "half": half}, reference="natural",
            n_folds=n_folds, ratio=route, outcome_learner=GLM(), pseudo_learner=GLM(),
            simultaneous=False, random_state=0, **extra,
        ).fit(panel, outcome="Y", id="id", **nodes))
    dose = {"natural": 0.0, "shift": 0.5, "half": -0.25}
    msm = MSM(design=lambda lab, h, rows: np.column_stack([np.ones(len(rows)), np.full(len(rows), dose[str(lab)])]),
              terms=("(intercept)", "dose"), design_kind="known")
    show(f"ltmle msm node policy folds={n_folds}", lambda: LTMLE(
        {"natural": natural, "shift": shift, "half": half}, msm=msm, n_folds=n_folds,
        outcome_learner=GLM(), pseudo_learner=GLM(), simultaneous=False, random_state=0,
    ).fit(panel, outcome="Y", id="id", **nodes))
