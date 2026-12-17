"""Which tiled pass holds the most, in (n, K) cells, with one tile and with the default tile."""
import os, sys, functools, tracemalloc, warnings
import numpy as np
import cleverly.fluctuation.node_arms as na
if os.environ.get("ONE_TILE"): na.TILE_BYTES = 2**40
import cleverly.msm as M, cleverly.inference.influence as I, cleverly.estimators.targeting as T
import cleverly.fluctuation.iterative as IT, cleverly.estimators.tmle as TM, cleverly.estimators._nuisance as NU
REC = {}
STACK = []
def wrap(mod, name, owner=None):
    target = owner or mod
    f = getattr(target, name)
    @functools.wraps(f)
    def g(*a, **k):
        if not tracemalloc.is_tracing(): return f(*a, **k)
        cur, pk = tracemalloc.get_traced_memory()
        if STACK: STACK[-1][1] = max(STACK[-1][1], pk)
        STACK.append([cur, cur]); tracemalloc.reset_peak()
        try: return f(*a, **k)
        finally:
            _, pk = tracemalloc.get_traced_memory()
            frame = STACK.pop(); top = max(frame[1], pk)
            REC[name] = max(REC.get(name, 0), top - frame[0])
            if STACK: STACK[-1][1] = max(STACK[-1][1], top)
            tracemalloc.reset_peak()
    setattr(target, name, g)
    for m in (M, I, T, IT, TM, NU):
        if m is not mod and getattr(m, name, None) is f: setattr(m, name, g)
for mod, name in [(T, "build_submodel"), (T, "_solve_submodel"), (IT, "apply_logistic"), (IT, "_solve_linear"),
                  (M, "solve_projection_tiles"), (M, "quadrature_shift"), (I, "_tiled_msm_projection"), (I, "msm_coefficients")]:
    wrap(mod, name)
wrap(None, "materialize", na.NodeArms); wrap(None, "read", na._Step); wrap(None, "read", T._MSMGrid); wrap(T, "_node_density")
exec(open(os.path.dirname(__file__) + "/pilot_b5.py").read().split("CONFIGS =")[0].split("from cleverly.msm import MSM")[1])
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
import pandas as pd
mods = tuple(x for x in os.environ.get("MODS", "").split(",") if x)
strata = int(os.environ.get("STRATA", "1"))
n = 3000
pk, K, p = peak(n, strata, mods, {}, 8)
cell = n * K * 8
print("peak cells", round(pk / cell, 2), "K", K, "p", p)
for k, v in sorted(REC.items(), key=lambda kv: -kv[1]): print(f"  {k:28s} {v / cell:6.2f}")
