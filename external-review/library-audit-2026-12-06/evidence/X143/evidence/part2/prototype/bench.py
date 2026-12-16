import time, numpy as np, sys
from cleverly.sensitivity._balance_bands import layout, Contrast, null_form
from nf3 import null_form3
rng = np.random.default_rng(0)
for n in [20000, 100000]:
    p = rng.uniform(0.2, 0.8, n); score = np.column_stack([1 - p, p]); clipped = score.copy()
    t_ = (rng.uniform(size=n) < p).astype(np.int64)
    X = rng.normal(size=(n, 365)) * rng.uniform(0.1, 50, 365) + rng.uniform(-30, 30, 365)
    w = rng.uniform(0.5, 2, n)
    lay = layout(score, clipped, w, X, (Contrast(1, (0,), None, (1, 0)),))
    t = time.time(); a = null_form(lay, t_); t0 = time.time() - t
    for ch in [512, 1024]:
        t = time.time(); b = null_form3(lay, t_, chunk=ch, fast=True); t1 = time.time() - t
        same = np.array_equal(a.se, b.se, equal_nan=True) and np.array_equal(a.centre, b.centre, equal_nan=True)
        print(n, "old", round(t0, 2), "chunk", ch, round(t1, 2), "bitwise", same, flush=True)
