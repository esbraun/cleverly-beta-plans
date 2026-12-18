"""X142 part G cell: coverage_test on an n x p normal design (spline basis where it fits).
Usage: cov.py n p draws mode (mode: time = wall; mem = tracemalloc peak over the design)."""
import json, sys, time, tracemalloc
import numpy as np
from cleverly.validation._density_checks import coverage_test
n, p, draws, mode = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rng = np.random.default_rng(0)
x = rng.standard_normal((n, p)); u = rng.random(n) ** 1.1
if mode == "mem":
    tracemalloc.start()
t = time.perf_counter()
r = coverage_test(u, x, [False] * p, np.random.default_rng(1), draws=draws)
out = {"n": n, "p": p, "draws": draws, "wall": time.perf_counter() - t, "basis": r.basis, "stat": r.statistic, "pvalue": r.pvalue,
       "local": [list(v) for v in r.local]}
if mode == "mem":
    out["peak_designs"] = tracemalloc.get_traced_memory()[1] / x.nbytes
print(json.dumps(out))
