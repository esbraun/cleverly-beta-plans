"""K2c stage 0: profile one default-grid penalty_path (n = 66,667, binary; p from argv) on main."""
import os
for v in ("OMP", "OPENBLAS", "MKL"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
import cProfile, pstats, sys, time
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L

n, p = 66_667, int(sys.argv[1])
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, max(p, 4)))[:, :p]
t = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
grid = L.default_penalty_grid(w, t, np.ones(n))
t0 = time.perf_counter(); L.penalty_path(w, t, None, grid); wall = time.perf_counter() - t0
print(f"unprofiled p={p}: {wall:.2f} s")
pr = cProfile.Profile(); pr.enable(); L.penalty_path(w, t, None, grid); pr.disable()
pstats.Stats(pr).sort_stats("tottime").print_stats(14)
