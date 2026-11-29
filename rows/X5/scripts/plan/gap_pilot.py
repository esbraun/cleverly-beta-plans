"""Rev 4 (M1, M2): finite-n pilot of the IPSI estimator on law S with the g error g_t = logit g -
t 2 W1 W2 at any n, with the pseudo-regressions fitted in sample (OWN_PSEUDO=fit, the ownsd.py
default) or at their true values (OWN_PSEUDO=oracle), and the truth cell (t = 0) on the same draws.
Prints, per effect, mean/ownSD with its Monte Carlo SE, and the targeting pass distribution.
Usage: [OWN_PSEUDO=oracle] gap_pilot.py <n> <t> [R] [seed]"""
import sys, numpy as np
import ownsd, pop
n, t = int(sys.argv[1]), float(sys.argv[2])
R = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 11
ownsd.N = n; ownsd.BOUND = 5 / (np.sqrt(n) * np.log(n))
Lg = pop.law_S("S"); F = ownsd.LawF("S")
e0 = pop.ipsi_fit(Lg, Lg.truth, ownsd.deltas); truth = pop.ipsi_effects(e0, ownsd.deltas)
rng = np.random.default_rng(seed)
err = {tt: {k: [] for k in truth} for tt in (0.0, t)}; its = {tt: [] for tt in (0.0, t)}; nfail = {0.0: 0, t: 0}
for r in range(R):
    d = F.draw(n, rng)
    for tt in ((0.0, t) if t else (0.0,)):
        nu = F.truth_arrays(d)
        if tt:
            nu["G"] = ownsd.ex(ownsd.lg(nu["G"]) - tt * 2 * d["W1"] * d["W2"])
        try:
            with np.errstate(all="ignore"):
                e, it = ownsd.ipsi_est(d, nu, "pc", True)
            if not all(np.isfinite(e[k]) for k in truth):
                raise FloatingPointError
        except (np.linalg.LinAlgError, FloatingPointError):
            nfail[tt] += 1; e, it = None, None
        if e is None:
            continue
        its[tt].append(it)
        for k in truth:
            err[tt][k].append(e[k] - truth[k])
for tt in ((0.0, t) if t else (0.0,)):
    out = f"pseudo={ownsd.PSEUDO} n={n} t={tt} R={R} seed={seed}"
    for k in truth:
        x = np.array(err[tt][k]); sd = x.std(ddof=1)
        out += f" | {k} {x.mean()/sd:+.3f}±{1/np.sqrt(R):.3f}"
    if t and tt and len(err[t][next(iter(truth))]) == len(err[0.0][next(iter(truth))]):
        dx = {k: np.array(err[t][k]) - np.array(err[0.0][k]) for k in truth}
        out += " | minus truth: " + " ".join(f"{k} {dx[k].mean()/np.std(err[t][k], ddof=1):+.3f}" for k in truth)
    i = np.array(its[tt])
    out += (f" | passes median {np.median(i):.0f} p90 {np.quantile(i, .9):.0f} p99 {np.quantile(i, .99):.0f}"
            f" max {i.max()} >=20 {np.mean(i >= 20):.3f} >=100 {np.mean(i >= 100):.3f} >=200 {np.mean(i >= 200):.4f} unconverged({ownsd.ipsi_est.__defaults__[0]}) {np.sum(i >= ownsd.ipsi_est.__defaults__[0] - 1)} >=500 {np.sum(i >= 499)} failed {nfail[tt]}")
    print(out, flush=True)
