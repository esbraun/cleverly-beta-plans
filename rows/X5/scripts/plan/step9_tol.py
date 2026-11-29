"""The step-9 basis tolerance (plan 2.3 step 9, rev 7): an SVD of the tilt columns keeps the
directions whose singular value exceeds max(n, k) * eps * s_max (numpy's matrix_rank default, the
rounding level).  For the first R fits of a p1 cell (seed 21, POP_TILT=engine), the g tilts of
passes 0 and 1 are solved (engine _newton_logistic, max_iter 50, tol 1e-12) on that basis, and
the script prints, per pass: how many directions are kept, the smallest kept singular value
relative to the largest, the largest dropped one, the largest score on the original columns
divided by sum(w), and the failure codes.  Replicate 37 of S0 p1 is printed in full.
Usage (from this folder): POP_TILT=engine step9_tol.py <law S|S0> [R]"""
import os, sys
import numpy as np, pop, ownsd
from cleverly.fluctuation.iterative import _newton_logistic

LAW = sys.argv[1]; R = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
F = ownsd.LawF(LAW); rng = np.random.default_rng(21)
orig = pop.tilt; got = []


def tilt(off, C, y, w, iters=200, tol=1e-14):
    got.append((np.array(off, float), np.asarray(C, float).reshape(len(y), -1), np.array(y, float), np.array(w, float)))
    return orig(off, C, y, w, iters=iters, tol=tol)


pop.tilt = tilt
stats = {0: [], 1: []}
for r in range(R):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
    got.clear()
    with np.errstate(all="ignore"):
        ownsd.ipsi_est(dd, nu, "p1", False, max_pass=3)
    for p, i in ((0, 0), (1, 3)):
        if i >= len(got):
            continue
        off, C, y, w = got[i]
        U, s, Vt = np.linalg.svd(C, full_matrices=False)
        tol = max(C.shape) * np.finfo(float).eps * s[0]
        keep = s > tol
        X = C @ Vt[keep].T
        eps, conv, det = _newton_logistic(X, y, off, w, max_iter=50, tol=1e-12)
        sc = np.max(np.abs(C.T @ (w * (y - pop.ex(off + X @ eps))))) / w.sum()
        rec = (int(keep.sum()), s[keep][-1] / s[0], (s[~keep].max() / s[0]) if (~keep).any() else 0.0,
               sc, conv, det.failure)
        stats[p].append(rec)
        if r == 37 and LAW == "S0":
            print(f"replicate 37 pass {p}: s/s_max {np.array2string(s / s[0], precision=3)}, keep {rec[0]},"
                  f" converged {conv}, code {det.failure}, largest score {sc:.2e}")
for p in (0, 1):
    st = stats[p]
    codes = {}
    for x in st:
        codes[x[5]] = codes.get(x[5], 0) + 1
    print(f"{LAW} p1 pass {p}, {len(st)} fits: directions kept {sorted({x[0] for x in st})};"
          f" smallest kept s/s_max {min(x[1] for x in st):.2e}; largest dropped {max(x[2] for x in st):.2e};"
          f" largest score {max(x[3] for x in st):.2e}; converged {sum(x[4] for x in st)}; codes {codes}")
