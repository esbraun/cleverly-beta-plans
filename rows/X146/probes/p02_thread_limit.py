"""X146 probe 02: does thread_limit() bound the threads of CatBoost, LightGBM and HGB fits?

The user guide (run-time-and-memory.md, "Use more cores") promises that cleverly limits the
native threads of gradient-boosted and BLAS-backed learners to one per model fit by default.
For each learner, fit through cleverly's fit_learner (which enters thread_limit()) and read
CPU time / wall time of the process during the fit. A ratio near 1 means one thread; near the
core count means unlimited.

Run: python -I p02_thread_limit.py
"""

from __future__ import annotations

import os
import time

import numpy as np
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.ensemble import HistGradientBoostingClassifier

from cleverly.learners import get_thread_limit
from cleverly.learners._fitting import fit_learner


def cpu_ratio(learner, x, y):
    t0, c0 = time.perf_counter(), time.process_time()
    fit_learner(learner, x, y)
    t1, c1 = time.perf_counter(), time.process_time()
    return (c1 - c0) / (t1 - t0), t1 - t0


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    n, p = 60_000, 50
    x = rng.normal(size=(n, p))
    y = (x[:, 0] + rng.normal(size=n) > 0).astype(float)
    print("cores", os.cpu_count(), "default limit", get_thread_limit())
    for name, learner in [
        ("catboost default", CatBoostClassifier(iterations=200, depth=6, verbose=0, allow_writing_files=False)),
        ("lightgbm default", LGBMClassifier(n_estimators=200, verbose=-1)),
        ("hgb default", HistGradientBoostingClassifier(max_iter=200, early_stopping=False)),
    ]:
        ratio, wall = cpu_ratio(learner, x, y)
        print(f"{name:20s} cpu/wall={ratio:.2f} wall={wall:.1f}s")
