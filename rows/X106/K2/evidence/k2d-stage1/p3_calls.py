"""Why P3 measured 2.7x against its 3.99 projection: time each path call of the 100k derivative
fit (``lambdas=None``) with the old solver (frozen copy) and the new one, in one process.

usage: PYTHONPATH=<K2d>/src:<K2d> python p3_calls.py   (threads 1)
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "NUMEXPR"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
import json, time, warnings
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.learners import GLM, _l1_logistic as L
from cleverly.estimators import CTMLE, ctmle
from tests.unit import _l1_reference as R

calls = []
original = L.penalty_path
def capture(x, y, weights, lambdas, classes=None, **kw):
    calls.append((np.array(x, dtype=float), np.asarray(y), None if weights is None else np.array(weights), np.array(lambdas, dtype=float), classes, kw.get("layer", "")))
    return original(x, y, weights, lambdas, classes, **kw)
L.penalty_path = capture; ctmle.penalty_path = capture
n = 100_000
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4))
t = rng.binomial(1, expit(.2 * w[:, 0] - .2 * w[:, 1]))
y = rng.binomial(1, expit(-.4 + .5 * (t > 0) + .3 * w[:, 0] - .2 * w[:, 1]))
frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"]); frame["A"] = t; frame["Y"] = y.astype(float)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    CTMLE(estimands=("ate",), outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
          n_folds=3, random_state=20261114, strategy="derivative").fit(frame, outcome="Y", treatment="A", covariates=list(frame.columns[:4]))
L.penalty_path = original
for x, yy, wt, grid, classes, layer in calls:
    times = {"old": [], "new": []}
    for _ in range(3):
        for name, mod in (("old", R), ("new", L)):
            s = time.perf_counter(); mod.penalty_path(x, yy, wt, grid, classes); times[name].append(time.perf_counter() - s)
    old, new = np.median(times["old"]), np.median(times["new"])
    print(json.dumps({"layer": layer, "n": len(yy), "penalties": len(grid), "ends_at_zero": bool(grid[-1] == 0),
                      "old_s": round(old, 3), "new_s": round(new, 3), "r": round(old / new, 2)}), flush=True)
