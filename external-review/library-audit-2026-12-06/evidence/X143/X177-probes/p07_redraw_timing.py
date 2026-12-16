"""X177 probe 07: warm timing of the point balance redraw reference at the work cap.

n = 100,000, 5 continuous covariates plus noise columns so m = 11 rows; the default B is
reduced to the cap 6e10 multiply-adds, which validation-methods.md prices at "about 30
seconds on one thread". Three warm calls with OMP/MKL/OpenBLAS threads fixed at 1 (argv[1]),
then three with the library default threads.
"""
from __future__ import annotations

import os
import sys

threads = sys.argv[1] if len(sys.argv) > 1 else "1"
if threads != "default":
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = threads

import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance

warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n, p = 100_000, 11
X = rng.normal(size=(n, p))
g = 1 / (1 + np.exp(-(0.8 * X[:, 0] - 0.5 * X[:, 1])))
a = (rng.random(n) < g).astype(float)
f = pd.DataFrame(X, columns=[f"W{i}" for i in range(p)])
f["A"] = a
f["Y"] = a + X[:, 0] + rng.normal(size=n)
res = TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
           q_bounds=(-30.0, 30.0), random_state=0).fit(f, outcome="Y", treatment="A").single()
for i in range(3):
    t0 = time.perf_counter()
    b = covariate_balance(res, random_state=0)
    dt = time.perf_counter() - t0
    print(f"threads={threads} call {i}: {dt:.1f}s draws={b.draws} reference={b.reference} rows={len(b.to_frame())}")
