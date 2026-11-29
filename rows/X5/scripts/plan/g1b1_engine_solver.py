"""Capture the b tilt of the IPSI g1+b1 population cell where pop.tilt's likelihood-only line search
stalls (pass 1), and solve that same problem with the engine's own _newton_logistic
(src/cleverly/fluctuation/iterative.py) at its defaults and with more steps.  Usage:
POP_TILT=engine g1b1_engine_solver.py"""
import sys, numpy as np, pop
sys.argv = ["final3.py", "S", "g1+b1"]
import final3 as f
sys.path.insert(0, "/home/user/cleverly-tmle/src")
from cleverly.fluctuation.iterative import _newton_logistic
from scipy.special import expit
orig = pop.tilt; cap = []
def wrap(off, C, y, w, iters=200, tol=1e-14):
    b = orig(off, C, y, w, iters, tol)
    if pop.TILT_SCORES[-1] > 1e-8 and not cap:
        cap.append((off.copy(), C.copy(), y.copy(), w.copy(), b.copy()))
    return b
pop.tilt = wrap
nu, pk, us = f.build("g1+b1")
pop.ipsi_fit(f.L, nu, f.deltas, max_iter=2)
off, C, y, w, b = cap[0]
sc = lambda b: C.T @ (w * (y - expit(off + C @ b)))
print("captured tilt: rows", C.shape, "weight sum", w.sum(), "pop.tilt score", np.abs(sc(b)).max())
print("singular values of sqrt(w) C:", np.linalg.svd(C * np.sqrt(w)[:, None], compute_uv=False))
for mi in (50, 2000):
    be, conv, det = _newton_logistic(C, y, off, w, max_iter=mi)
    print(f"engine _newton_logistic max_iter={mi}: converged {conv}, failure {det.failure}, score {np.abs(sc(be)).max():.2e}")
