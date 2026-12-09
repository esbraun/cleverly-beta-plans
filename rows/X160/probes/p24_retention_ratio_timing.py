"""X160-F2 review-1 minor 7: tracemalloc retention (cur) and peak of rank_exposures(keep_fits=True)
at the pin, n = 1,500 and 5,000, m = 8 and 32, and the wall time with and without tracemalloc.
Retention includes the influence curves. Run from /tmp with the cleverly-tmle venv and -I.
"""
import time, gc, tracemalloc, warnings, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/cleverly-tmle/tests/unit")
from test_rank_exposures_retention import _frame, _estimator, _run
def frame(n, m):
    f = _frame(n=n)
    for i in range(m - 3):
        f[f"X{i+4}"] = np.random.default_rng(i).binomial(1, 0.5, n)
    return f, tuple(f"X{i}" for i in range(1, m + 1))
_run(_frame(n=200), keep_fits=False)
for n in (1500, 5000):
  for m in (8, 32):
    f, c = frame(n, m)
    for tm in (False, True):
        gc.collect()
        if tm: tracemalloc.start()
        t = time.perf_counter(); r = _run(f, keep_fits=True, candidates=c, estimator=_estimator()); dt = time.perf_counter() - t
        if tm:
            cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
            print(n, m, "tm", round(dt, 2), "cur MB", round(cur/1e6, 1), "peak MB", round(peak/1e6, 1))
        else:
            print(n, m, "plain", round(dt, 2))
        del r
