"""Refit SELECTION: unmargined draw >= traced peak; margined >= RSS peak; minimize sum of ratios."""
# p06: resident-set peaks; p07: tracemalloc peaks. Usage: python fit.py (reads RECORDS from the test).
import sys
# Run from a cleverly-tmle checkout (PYTHONPATH=.) at the X169-F2 branch.
import numpy as np
from scipy.optimize import linprog
from tests.unit.test_survival_ctmle_memory_guard import RECORDS
M, T, STACK = 1.35, 20, 4.0
A, f, b, src = [], [], [], []
for n, w, a, h, folds, pooled, st, pk in RECORDS:
    cells = 8.0 * n * T
    A.append([cells, cells * a, cells * a * h, cells * w]); f.append(8 * STACK * st); b.append(pk)
A, f, b = np.array(A), np.array(f), np.array(b)
rss = np.array([i < 4 for i in range(len(RECORDS))])
need = np.where(rss, b / M, b)  # A x + f >= need
res = linprog((A / b[:, None]).sum(0), A_ub=-A, b_ub=f - need, bounds=[(0, None)] * 4, method="highs")
print(res.status, res.x)
x = np.ceil(res.x * 100) / 100
pred = M * (A @ x + f)
for r, p, pk, s in zip(RECORDS, pred, b, rss):
    print(r[:6], "rss" if s else "traced", round(p / pk, 3), round(p / M / pk, 3))
print("rounded", x)
