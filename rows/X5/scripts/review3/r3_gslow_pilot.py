"""Review 3: finite-n pilot of the gated g_slow rungs (r = 1/3) of plan 5.4, in own SD, with the
truth cell on the same draws.  Wraps the plan's ownsd.py (IPSI estimator, nuisances at their
declared limits, no cross-fitting).  Usage (from this directory):
  python r3_gslow_pilot.py <n> <t> [R] [seed]
t = 0 gives the truth cell.  Prints mean/ownSD per effect, P(equivalent) at R = 2,000, and the\ndistribution of targeting passes (the engine's Targeting default is max_iter = 20)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan"))
import numpy as np
from scipy.stats import norm
import ownsd, pop
from lawS import ipsi_sd
n, t = int(sys.argv[1]), float(sys.argv[2])
R = int(sys.argv[3]) if len(sys.argv) > 3 else 300
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
ownsd.N = n; ownsd.BOUND = 5 / (np.sqrt(n) * np.log(n))
Lg = pop.law_S("S"); F = ownsd.LawF("S")
e0 = pop.ipsi_fit(Lg, Lg.truth, ownsd.deltas); truth = pop.ipsi_effects(e0, ownsd.deltas)
rng = np.random.default_rng(seed); errs = {k: [] for k in truth}; its = []; nfail = 0
for r in range(R):
    d = F.draw(n, rng); nu = F.truth_arrays(d)
    if t:
        nu["G"] = ownsd.ex(ownsd.lg(nu["G"]) - t * 2 * d["W1"] * d["W2"])
    try:
        with np.errstate(all="ignore"):
            e, it = ownsd.ipsi_est(d, nu, "pc", True)
    except (np.linalg.LinAlgError, FloatingPointError):
        nfail += 1; continue
    its.append(it)
    for k in truth:
        errs[k].append(e[k] - truth[k])
pequ = lambda b, RR=2000: norm.cdf(np.sqrt(RR) * (0.25 - abs(b)) - 2.5758) - norm.cdf(-np.sqrt(RR) * (0.25 + abs(b)) + 2.5758)
out = f"n={n} t={t} R={R} seed={seed}"
for k in truth:
    x = np.array(errs[k]); b = x.mean() / x.std(ddof=1)
    out += f" | {k} {b:+.3f} (P_eq@2000 {pequ(b):.3f})"
its = np.array(its)
out += (f" | passes median {np.median(its):.0f} p90 {np.quantile(its, 0.9):.0f} max {its.max()}"
        f" share>20 {np.mean(its >= 20):.3f} unconverged(500) {np.sum(its >= 499)} failed {nfail}")
print(out, flush=True)
