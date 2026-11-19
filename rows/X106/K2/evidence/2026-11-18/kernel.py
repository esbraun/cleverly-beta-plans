"""Kernel check (acceptance review finding 2): the per-row comprehension against columns_for.

Run from a K2a worktree with PYTHONPATH=<worktree>/src, threads at 1. Prints microseconds per row
for each form at n = 100,000 (binary arms, draws seeded 20261114), best of 7 repeats of 5 calls.
"""
import json, sys, timeit
import numpy as np
from cleverly.estimators._nuisance import Propensity

n = 100_000
levels = np.random.default_rng(20261114).binomial(1, 0.4, size=n).astype(float)
p = Propensity(np.full((n, 2), 0.5), (0.0, 1.0), simplex=True)
per_row = lambda: np.array([p.column_for(float(a)) for a in levels], dtype=int)
one_pass = lambda: p.columns_for(levels)
assert np.array_equal(per_row(), one_pass())
out = {"n": n, "path": Propensity.__module__ and sys.modules["cleverly"].__file__}
for name, f in (("per_row", per_row), ("columns_for", one_pass)):
    best = min(timeit.repeat(f, number=5, repeat=7)) / 5
    out[name + "_ms_per_call"] = round(best * 1e3, 3)
    out[name + "_us_per_row"] = round(best * 1e6 / n, 4)
print(json.dumps(out))
