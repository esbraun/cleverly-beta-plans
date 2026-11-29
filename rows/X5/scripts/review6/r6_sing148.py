"""Replay S0 p1 replicate 148 (seed 21) under POP_TILT=engine and list every inner solve whose
failure code is singular_hessian, with its pass, its position in the pass (0 = g tilt), its column
count and the RMS of each column.  Tests whether the 13 extra singular-Hessian codes of S0 p1 come
from the first-pass g tilt (the plan's attribution) or from later passes.
Usage (from this folder): POP_TILT=engine r6_sing148.py [passes] [replicate]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np, pop, ownsd
P = int(sys.argv[1]) if len(sys.argv) > 1 else 40
REP = int(sys.argv[2]) if len(sys.argv) > 2 else 148
F = ownsd.LawF("S0"); rng = np.random.default_rng(21)
for r in range(REP + 1):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
orig = pop.tilt; calls = []
def tilt(off, C, y, w, iters=200, tol=1e-14):
    beta = orig(off, C, y, w, iters=iters, tol=tol)
    C = np.asarray(C, float).reshape(len(y), -1)
    calls.append((C.shape[1], pop.TILT_FAIL[-1] if pop.TILT_FAIL else None,
                  np.round(np.sqrt(np.mean(C ** 2, axis=0)), 4).tolist()))
    return beta
pop.tilt = tilt
with np.errstate(all="ignore"):
    e, it = ownsd.ipsi_est(dd, nu, "p1", False, max_pass=P)
print(f"replicate {REP}: passes run {it + 1}, solves {len(calls)}")
codes = {}
for i, (k, f, rms) in enumerate(calls):
    codes[f] = codes.get(f, 0) + 1
    if f == "singular_hessian":
        print(f"  solve {i} (pass {i // 3}, position {i % 3}): {k} columns, RMS {rms}")
print("codes:", codes)
