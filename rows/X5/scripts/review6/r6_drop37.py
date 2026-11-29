"""S0 p1 replicate 37 (seed 21), the pass-1 g tilt that returns singular_hessian on a converged
solve (r6_sing_S0_p1.txt).  Solves it (engine _newton_logistic) on the full 5 columns and on an SVD
basis that keeps the singular directions above a relative tolerance, and prints the largest
absolute score on the original 5 columns, divided by n, for each: what a rank-revealed basis
leaves unsolved when its tolerance drops a near-dependent but not exactly dependent direction.
Usage (from this folder): POP_TILT=engine r6_drop37.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np, pop, ownsd
from cleverly.fluctuation.iterative import _newton_logistic
F = ownsd.LawF("S0"); rng = np.random.default_rng(21)
for r in range(38):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
orig = pop.tilt; got = []
def tilt(off, C, y, w, iters=200, tol=1e-14):
    got.append((np.array(off, float), np.asarray(C, float).reshape(len(y), -1), np.array(y, float), np.array(w, float)))
    return orig(off, C, y, w, iters=iters, tol=tol)
pop.tilt = tilt
with np.errstate(all="ignore"):
    ownsd.ipsi_est(dd, nu, "p1", False, max_pass=3)
off, C, y, w = got[3]
U, s, Vt = np.linalg.svd(C, full_matrices=False)
print("singular values / largest:", np.array2string(s / s[0], precision=3))
for rtol in (None, 1e-10, 1e-8, 1e-6, 1e-5):
    if rtol is None:
        X, label = C, "full 5 columns"
    else:
        keep = s / s[0] > rtol; X = C @ Vt[keep].T; label = f"SVD basis, rtol {rtol:g}: {int(keep.sum())} directions"
    eps, conv, det = _newton_logistic(X, y, off, w, max_iter=50, tol=1e-12)
    p = pop.ex(off + X @ eps)
    sc = np.max(np.abs(C.T @ (w * (y - p)))) / w.sum()
    print(f"{label}: converged {conv}, code {det.failure}, cond {det.hessian_condition:.2e}, "
          f"largest score on the 5 columns {sc:.2e}")
