import os, sys
for v in ("OMP", "OPENBLAS", "MKL"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cProfile, pstats, numpy as np
import importlib
from cleverly.learners import _l1_logistic as L
sys.argv = ["x", sys.argv[1], sys.argv[2], sys.argv[3]]
from common import data
mod = importlib.import_module(os.environ.get("MOD", "pn"))
n, p, K = map(int, sys.argv[1:4])
x, t = data(n, p, K)
grid = L.default_penalty_grid(x, t, np.ones(n))
pr = cProfile.Profile(); pr.enable(); mod.path(x, t, None, grid); pr.disable()
pstats.Stats(pr).sort_stats("tottime").print_stats(12)
