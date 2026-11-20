"""K2d stage 1 (copied from k2c-stage1/share.py, plus the derivative_cv case): share s of penalty_path in the public lasso fit (harness probe law, default grid).

usage: share.py N P STRATEGY   (STRATEGY lasso or derivative_cv; threads 1). Prints fit seconds, path seconds, s, and path calls.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "NUMEXPR"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
import json, sys, time
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE
from cleverly.estimators import ctmle as C
from cleverly.learners import GLM

n, p = int(sys.argv[1]), int(sys.argv[2])
strategy = sys.argv[3] if len(sys.argv) > 3 else "lasso"
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4))
t = rng.binomial(1, expit(.2 * w[:, 0] - .2 * w[:, 1]))
y = rng.binomial(1, expit(-.4 + .5 * (t > 0) + .3 * w[:, 0] - .2 * w[:, 1]))
names = [f"W{j + 1}" for j in range(p)]
if p > 4:
    w = np.column_stack([w, rng.normal(size=(n, p - 4))])
frame = pd.DataFrame(w, columns=names); frame["A"] = t; frame["Y"] = y.astype(float)
spent = {"s": 0.0, "calls": 0}
orig = C.penalty_path
def timed(*a, **k):
    s0 = time.perf_counter(); out = orig(*a, **k); spent["s"] += time.perf_counter() - s0; spent["calls"] += 1
    return out
C.penalty_path = timed
orig_cv = C.cv_penalty
def timed_cv(*a, **k):
    s0 = time.perf_counter(); out = orig_cv(*a, **k); spent["s"] += time.perf_counter() - s0; spent["calls"] += 1
    return out
C.cv_penalty = timed_cv
engine = CTMLE(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
               n_folds=3, random_state=20261114, estimands=("ate",),
               **({"strategy": "lasso"} if strategy == "lasso" else {"strategy": "derivative", "lambdas": None}))
s0 = time.perf_counter(); engine.fit(frame, outcome="Y", treatment="A", covariates=names); fit = time.perf_counter() - s0
import cleverly
print(json.dumps({"n": n, "p": p, "strategy": strategy, "cleverly": cleverly.__file__, "fit_s": round(fit, 2), "path_s": round(spent["s"], 2),
                  "share": round(spent["s"] / fit, 3), "path_calls": spent["calls"]}))
