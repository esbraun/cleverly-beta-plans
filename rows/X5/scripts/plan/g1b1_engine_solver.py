"""Capture the b tilt of the IPSI g1+b1 population cell where a likelihood-only line search with the
log-likelihood written as y*eta - log(1 + e^eta) stalls (pop.tilt's solver without its score-based
acceptance), and solve that same problem with the engine's own _newton_logistic
(src/cleverly/fluctuation/iterative.py) at its defaults and with more steps.
Usage: g1b1_engine_solver.py   (run with the default POP_TILT, not POP_TILT=engine)"""
import sys, numpy as np, pop
sys.argv = ["final3.py", "S", "g1+b1"]
import final3 as f
sys.path.insert(0, "/home/user/cleverly-tmle/src")
from cleverly.fluctuation.iterative import _newton_logistic
from scipy.special import expit


def tilt_lik(off, C, y, w, iters=200, tol=1e-14):
    """pop.tilt's Newton solve with a likelihood-only line search (no score-based acceptance)."""
    beta = np.zeros(C.shape[1])
    ll = lambda b: np.sum(w * (y * (off + C @ b) - np.logaddexp(0, off + C @ b)))
    cur = ll(beta)
    for _ in range(iters):
        mu = expit(off + C @ beta); sc = C.T @ (w * (y - mu))
        if np.max(np.abs(sc)) < tol:
            break
        J = (C * (w * mu * (1 - mu))[:, None]).T @ C
        step = np.linalg.lstsq(J, sc, rcond=1e-12)[0]; s = 1.0
        for _ in range(60):
            if ll(beta + s * step) >= cur - 1e-15 * max(1.0, abs(cur)):
                break
            s *= 0.5
        else:
            break  # every halving rejected: the stall
        beta = beta + s * step; cur = ll(beta)
    pop.TILT_SCORES.append(float(np.max(np.abs(C.T @ (w * (y - expit(off + C @ beta)))))))
    return beta


cap = []
def wrap(off, C, y, w, iters=200, tol=1e-14):
    b = tilt_lik(off, C, y, w, iters, tol)
    if pop.TILT_SCORES[-1] > 1e-8 and not cap:
        cap.append((off.copy(), C.copy(), y.copy(), w.copy(), b.copy()))
    return b
pop.tilt = wrap
nu, pk, us = f.build("g1+b1")
pop.ipsi_fit(f.L, nu, f.deltas, max_iter=3)
if not cap:
    sys.exit("no stalled tilt captured")
off, C, y, w, b = cap[0]
sc = lambda b: C.T @ (w * (y - expit(off + C @ b)))
print("captured tilt: rows", C.shape, "weight sum", w.sum(), "likelihood-only score", np.abs(sc(b)).max())
print("singular values of sqrt(w) C:", np.linalg.svd(C * np.sqrt(w)[:, None], compute_uv=False))
for mi in (50, 2000):
    be, conv, det = _newton_logistic(C, y, off, w, max_iter=mi)
    print(f"engine _newton_logistic max_iter={mi}: converged {conv}, failure {det.failure}, score {np.abs(sc(be)).max():.2e}")
