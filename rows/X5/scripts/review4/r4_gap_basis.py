"""Review 4: which part of the fitted pseudo-regressions makes the IPSI g-cell gap.
Three versions of the pseudo-regressions in ownsd.ipsi_est, on the same draws:
  fit    - the pilot's in-sample cubic fits (the plan's gap_pilot.py default);
  basis  - the same cubic basis at its large-sample coefficients (fitted once on n = 400,000
           draws and then held fixed), so only the basis approximation error remains;
  oracle - the true pseudo-regressions (OWN_PSEUDO=oracle).
If the gap (g cell minus truth cell, te[2], own SD) under 'basis' matches 'fit', the basis
approximation error drives it (the plan's account); if it matches 'oracle', the in-sample
estimation error does.  Usage: r4_gap_basis.py <n> <t> [R] [seed]"""
import sys, os, numpy as np
sys.path.insert(0, "../plan")
import ownsd, pop
n, t = int(sys.argv[1]), float(sys.argv[2])
R = int(sys.argv[3]) if len(sys.argv) > 3 else 500
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 41
F = ownsd.LawF("S"); Lg = pop.law_S("S")
e0 = pop.ipsi_fit(Lg, Lg.truth, ownsd.deltas); truth = pop.ipsi_effects(e0, ownsd.deltas)
orig_ls, orig_wl = ownsd.ls, ownsd.wlogit
# record the large-sample coefficients of the four ls calls and the one wlogit call
rec = {"ls": [], "wl": []}
ownsd.ls = lambda X, y: (rec["ls"].append(orig_ls(X, y)), rec["ls"][-1])[1]
ownsd.wlogit = lambda X, y, w: (rec["wl"].append(orig_wl(X, y, w)), rec["wl"][-1])[1]
big = F.draw(400_000, np.random.default_rng(12345)); nb = F.truth_arrays(big)
ownsd.BOUND = 5 / (np.sqrt(n) * np.log(n))
with np.errstate(all="ignore"):
    ownsd.ipsi_est(big, nb, "pc", True, max_pass=1)
LS, WL = rec["ls"][:4], rec["wl"][:1]
def mode(m):
    ownsd.PSEUDO = "oracle" if m == "oracle" else "fit"
    if m == "basis":
        it_ls, it_wl = iter([]), iter([])
        def ls(X, y, _s=[0]):
            c = LS[_s[0] % 4]; _s[0] += 1; return c
        def wl(X, y, w):
            return WL[0]
        ownsd.ls, ownsd.wlogit = ls, wl
    else:
        ownsd.ls, ownsd.wlogit = orig_ls, orig_wl
ownsd.N = n
modes = ("fit", "basis", "oracle")
err = {(m, tt): {k: [] for k in truth} for m in modes for tt in (0.0, t)}
rng = np.random.default_rng(seed); nfail = 0
for r in range(R):
    d = F.draw(n, rng); res = {}
    try:
        for m in modes:
            mode(m)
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
print(f"n={n} t={t} R={R} seed={seed} failed={nfail}")
for m in modes:
    out = f"  {m:6s}"
    for k in ("te[0.5]", "te[2.0]", "ie[2.0]"):
        x0, x1 = np.array(err[(m, 0.0)][k]), np.array(err[(m, t)][k]); sd = x1.std(ddof=1)
        dx = x1 - x0
        out += f" | {k} g {x1.mean()/sd:+.3f} truth {x0.mean()/x0.std(ddof=1):+.3f} gap {dx.mean()/sd:+.3f}±{dx.std(ddof=1)/sd/np.sqrt(len(dx)):.3f}"
    print(out, flush=True)
