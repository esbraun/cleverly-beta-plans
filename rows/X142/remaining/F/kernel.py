"""X142 part F kernel cell: DoseSecondOrder fit on an n x p design (one dose, column 0).
Usage: kernel.py n p mode   (mode: mem = tracemalloc peak / design; time = wall seconds)"""
import json, sys, time, tracemalloc
import numpy as np
from cleverly.learners.library import DoseSecondOrder
n, p, mode = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
rng = np.random.default_rng(0)
x = rng.standard_normal((n, p))
y = (rng.random(n) < 1 / (1 + np.exp(-x[:, 0] - 0.5 * x[:, 0] ** 2 * x[:, 1]))).astype(int)
if mode == "mem":
    tracemalloc.start()
t = time.perf_counter()
m = DoseSecondOrder(dose_columns=(0,), C=1.0).fit(x, y)
wall = time.perf_counter() - t
out = {"n": n, "p": p, "wall": wall, "n_iter": int(m.model_.named_steps["model"].n_iter_[0]),
       "coef_sum": float(m.model_.named_steps["model"].coef_.sum())}
if mode == "mem":
    out["peak_designs"] = tracemalloc.get_traced_memory()[1] / x.nbytes
print(json.dumps(out))
