"""K2d stage 1: path ratio r of the port, five alternating runs, n = 66,667, default grid.

usage: ratio.py P   (run from the K2d worktree, threads 1). The baseline is the frozen copy of
main's module (tests/unit/_l1_reference.py, byte-identical solver), in the same process. The
"with_kkt" arm adds a `_kkt` recomputation of each stored residual, as rev 2 planned.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "NUMEXPR"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
import json, sys, time
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L
sys.path.insert(0, os.path.join(os.path.dirname(L.__file__), "..", "..", "..", "tests", "unit"))
import _l1_reference as R  # noqa: E402

p = int(sys.argv[1]); n = 66_667
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, max(p, 4)))[:, :p]
t = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
grid = L.default_penalty_grid(w, t, np.ones(n))
newton = L._newton
def with_kkt(problem, point, penalty, previous):
    out = newton(problem, point, penalty, previous)
    problem.kkt(out.intercept, out.coef, penalty)
    return out
times = {"base": [], "new": [], "with_kkt": []}
for r in range(5):
    t0 = time.perf_counter(); R.penalty_path(w, t, None, grid); times["base"].append(time.perf_counter() - t0)
    t0 = time.perf_counter(); L.penalty_path(w, t, None, grid); times["new"].append(time.perf_counter() - t0)
    L._newton = with_kkt
    try:
        t0 = time.perf_counter(); L.penalty_path(w, t, None, grid); times["with_kkt"].append(time.perf_counter() - t0)
    finally:
        L._newton = newton
med = {k: float(np.median(v)) for k, v in times.items()}
print(json.dumps({"p": p, "n": n, "median_s": med, "r": med["base"] / med["new"],
                  "r_with_kkt": med["base"] / med["with_kkt"], "runs": times}))
