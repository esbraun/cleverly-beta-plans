"""Capture the stalled q tilt of one slow q2 replicate and test whether its score equation has a
root: solve it again with scipy's BFGS on the same objective and report the attained score.
Usage: stall_q2b.py <seed> <rep>"""
import sys, numpy as np, pop, ownsd
from scipy.optimize import minimize
from scipy.special import expit
seed, rep = int(sys.argv[1]), int(sys.argv[2])
F = ownsd.LawF("S"); Lg = pop.law_S("S"); co = ownsd.glm_coefs(Lg)
rng = np.random.default_rng(seed)
for r in range(rep + 1):
    dd = F.draw(ownsd.N, rng); nu = F.truth_arrays(dd)
nu = ownsd.apply_version(nu, "q2", dd, co, True)
orig = pop.tilt; cap = []
def wrap(off, C, y, w, iters=200, tol=1e-14):
    b = orig(off, C, y, w, iters, tol)
    if pop.TILT_SCORES[-1] > 1e-6 and not cap:
        cap.append((off.copy(), C.copy(), y.copy(), w.copy(), b.copy()))
    return b
pop.tilt = wrap
with np.errstate(all="ignore"):
    ownsd.ipsi_est(dd, nu, "pc", True, max_pass=2)
off, C, y, w, b = cap[0]
sc = lambda b: C.T @ (w * (y - expit(off + C @ b)))
print("columns", C.shape, "col max", np.abs(C).max(0).round(3), "singular values", np.linalg.svd(C * np.sqrt(w)[:, None], compute_uv=False).round(6))
print("pop.tilt score", np.abs(sc(b)).max(), "beta", b.round(4))
nll = lambda b: -np.sum(w * (y * (off + C @ b) - np.logaddexp(0, off + C @ b)))
res = minimize(nll, b, jac=lambda b: -sc(b), method="BFGS", options={"gtol": 1e-14, "maxiter": 20000})
print("BFGS score", np.abs(sc(res.x)).max(), "beta", res.x.round(4), "nll change", nll(b) - res.fun, res.message)
print("y range", y.min(), y.max(), "unique y", np.unique(y)[:5])

# The same problem through a copy of pop.tilt that refuses to move when no halving is accepted
# (as the engine's _newton_logistic stops with line_search_exhausted), and through the engine's
# own _newton_logistic.
def tilt_fixed(off, C, y, w, iters=200):
    beta = np.zeros(C.shape[1]); ll = -nll_o(off, C, y, w, beta)
    for used in range(1, iters + 1):
        mu = expit(off + C @ beta); g = C.T @ (w * (y - mu))
        if np.abs(g).max() < 1e-14:
            break
        J = (C * (w * mu * (1 - mu))[:, None]).T @ C
        step = np.linalg.lstsq(J, g, rcond=1e-12)[0]; s = 1.0; ok = False
        for _ in range(60):
            cand = -nll_o(off, C, y, w, beta + s * step)
            if cand >= ll - 1e-15 * max(1.0, abs(ll)):
                ok = True; break
            s *= 0.5
        if not ok:
            return beta, used, "line search exhausted"
        beta = beta + s * step; ll = cand
    return beta, used, "done"
nll_o = lambda off, C, y, w, b: -np.sum(w * (y * (off + C @ b) - np.logaddexp(0, off + C @ b)))
bf, used, why = tilt_fixed(off, C, y, w, 2000)
print("fixed copy:", why, "after", used, "steps; score", np.abs(sc(bf)).max(), "beta", bf.round(3))
sys.path.insert(0, "/home/user/cleverly-tmle/src")
from cleverly.fluctuation.iterative import _newton_logistic
be, conv, det = _newton_logistic(C, y, off, w, max_iter=2000, tol=1e-12)
print("engine _newton_logistic (max_iter 2000):", conv, det.failure, "score", np.abs(sc(be)).max(), "beta", be.round(3))
be, conv, det = _newton_logistic(C, y, off, w)
print("engine _newton_logistic (default 50):", conv, det.failure, "score", np.abs(sc(be)).max())
