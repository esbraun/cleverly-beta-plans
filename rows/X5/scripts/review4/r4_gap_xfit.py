"""Review 4: the IPSI g-cell gap with the pilot's cubic pseudo-regressions cross-fitted (K folds:
each row's prediction from coefficients fitted on the other folds), against the in-sample fit, on
the same draws.  This separates an own-observation (in-sample) term from the estimation error
itself.  Usage: r4_gap_xfit.py <n> <t> [R] [seed] [K]"""
import sys, numpy as np
sys.path.insert(0, "../plan")
import ownsd, pop
n, t = int(sys.argv[1]), float(sys.argv[2])
R = int(sys.argv[3]) if len(sys.argv) > 3 else 500
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 47
K = int(sys.argv[5]) if len(sys.argv) > 5 else 2
F = ownsd.LawF("S"); Lg = pop.law_S("S")
e0 = pop.ipsi_fit(Lg, Lg.truth, ownsd.deltas); truth = pop.ipsi_effects(e0, ownsd.deltas)
orig_ls, orig_wl = ownsd.ls, ownsd.wlogit
fold = np.arange(n) % K
class CF:
    """Coefficients per fold; X @ CF gives each row its out-of-fold prediction."""
    __array_ufunc__ = None
    def __init__(self, coefs): self.c = coefs
    def __rmatmul__(self, X):
        out = np.empty(X.shape[0])
        for k in range(K):
            m = fold == k; out[m] = X[m] @ self.c[k]
        return out
xls = lambda X, y: CF([orig_ls(X[fold != k], y[fold != k]) for k in range(K)])
xwl = lambda X, y, w: CF([orig_wl(X[fold != k], y[fold != k], w[fold != k] / w[fold != k].sum()) for k in range(K)])
ownsd.N = n; ownsd.BOUND = 5 / (np.sqrt(n) * np.log(n))
modes = ("fit", "xfit")
err = {(m, tt): {k: [] for k in truth} for m in modes for tt in (0.0, t)}
rng = np.random.default_rng(seed); nfail = 0
for r in range(R):
    d = F.draw(n, rng); res = {}
    try:
        for m in modes:
            ownsd.ls, ownsd.wlogit = (xls, xwl) if m == "xfit" else (orig_ls, orig_wl)
            for tt in (0.0, t):
                nu = F.truth_arrays(d)
                if tt:
                    nu["G"] = ownsd.ex(ownsd.lg(nu["G"]) - tt * 2 * d["W1"] * d["W2"])
                with np.errstate(all="ignore"):
                    e, _ = ownsd.ipsi_est(d, nu, "pc", True)
                if not all(np.isfinite(e[k]) for k in truth):
                    raise FloatingPointError
                res[(m, tt)] = e
    except (np.linalg.LinAlgError, FloatingPointError):
        nfail += 1; continue
    for key, e in res.items():
        for k in truth:
            err[key][k].append(e[k] - truth[k])
print(f"n={n} t={t} R={R} seed={seed} K={K} failed={nfail}")
for m in modes:
    out = f"  {m:5s}"
    for k in ("te[0.5]", "te[2.0]", "ie[2.0]"):
        x0, x1 = np.array(err[(m, 0.0)][k]), np.array(err[(m, t)][k]); sd = x1.std(ddof=1); dx = x1 - x0
        out += f" | {k} g {x1.mean()/sd:+.3f} truth {x0.mean()/x0.std(ddof=1):+.3f} gap {dx.mean()/sd:+.3f}±{dx.std(ddof=1)/sd/np.sqrt(len(dx)):.3f}"
    print(out, flush=True)
