"""X176 probe p01: cost of the default linear quantile LP that marginal_bounds fits.

marginal.py _default_quantile_candidates fits sklearn QuantileRegressor(solver="highs") per
fold half, per side, per arm, per gamma. Time one such fit at the training size a fold half has
on an n-row fit (about n/2 treated x 4/5 other folds x 1/2 half = n/5 rows), on p encoded columns.
"""
import sys, time
import numpy as np
from sklearn.linear_model import QuantileRegressor

rng = np.random.default_rng(0)
for m, p in [(int(a), int(b)) for a, b in (s.split("x") for s in sys.argv[1:])]:
    x = rng.standard_normal((m, p))
    y = x[:, :5].sum(1) + rng.standard_normal(m)
    t = time.perf_counter()
    QuantileRegressor(quantile=2 / 3, alpha=0.0, solver="highs").fit(x, y)
    print(f"rows={m} p={p} wall={time.perf_counter() - t:.1f}s", flush=True)
