import numpy as np, time, sys, importlib
from cleverly.estimators import atmle
import h3

STATS = []
ORIG_PATH = atmle._RLoss.path
import os, importlib as _il
HMOD = [_il.import_module(os.environ.get("HMOD", "h3"))]

def polish(G, b, lam, start, steps):
    return atmle._lasso(G, b, lam, start, steps, None)

def homotopy_path_method(self, grid):
    values = np.asarray(grid, dtype=float)
    if not (self.usable.size and values.size > 1 and np.all(values > 0)):
        return ORIG_PATH(self, grid)
    st = {}
    out = HMOD[0].homotopy_path(self.gram, self.linear, values, polish, stats=st)
    STATS.append(st)
    res = []
    for lam, x in zip(values, out):
        r = atmle._optimality(self.gram, self.linear, float(lam), x)
        if not r <= self.tolerance():
            atmle._not_optimal(float(lam), r, self.tolerance())
        if r > atmle._slack(self.linear, float(lam)):
            self.inexact += 1
        res.append(self.coefficients(x))
    return res

def select(X, m, r, k, inner, homotopy):
    atmle._RLoss.path = homotopy_path_method if homotopy else ORIG_PATH
    try:
        return atmle.select_working_model(X, m, r, k, inner)
    finally:
        atmle._RLoss.path = ORIG_PATH
