"""Writes the replicate-37 tolerance fixture of plan 4.1 (rev 7.1): the second-pass (pass 1) g tilt
of S0 p1 replicate 37 (seed 21, POP_TILT=engine, this folder's ownsd sampler), as arrays offset
(n), columns (n x 5), y (A, n) and weights (n), to s0_p1_rep37_gtilt.npz.  The PR copies the file
to cleverly-tmle tests/unit/mediation_fixtures/.  It then checks, on the file as written, what the
unit test asserts: the rounding-level basis of 2.3 step 9 (max(n, k) eps s_max) keeps all five
directions, the solve converges with every score on the original columns below 1e-10 and the code
singular_hessian; the loose-tolerance mutation (relative 1e-6) drops one direction and leaves a
score above 1e-10.
Usage (from this folder): POP_TILT=engine make_rep37_fixture.py"""
import hashlib
import numpy as np, pop, ownsd
from cleverly.fluctuation.iterative import _newton_logistic

OUT = "s0_p1_rep37_gtilt.npz"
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
np.savez_compressed(OUT, offset=off, columns=C, y=y, weights=w)

z = np.load(OUT); off, C, y, w = z["offset"], z["columns"], z["y"], z["weights"]
print(f"{OUT}: n {len(y)}, columns {C.shape[1]}, sha256 {hashlib.sha256(open(OUT, 'rb').read()).hexdigest()[:16]}")
U, s, Vt = np.linalg.svd(C, full_matrices=False)
print("singular values / largest:", np.array2string(s / s[0], precision=3))
for label, keep in (("rounding level", s > max(C.shape) * np.finfo(float).eps * s[0]), ("relative 1e-6", s / s[0] > 1e-6)):
    X = C @ Vt[keep].T
    eps, conv, det = _newton_logistic(X, y, off, w, max_iter=50, tol=1e-12)
    sc = np.max(np.abs(C.T @ (w * (y - pop.ex(off + X @ eps))))) / w.sum()
    print(f"{label}: {int(keep.sum())} directions, converged {conv}, code {det.failure}, largest score {sc:.2e},"
          f" below 1e-10: {sc < 1e-10}")
