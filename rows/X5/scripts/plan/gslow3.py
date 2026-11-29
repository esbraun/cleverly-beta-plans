"""Rev 3 g_slow ladder: perturbation inside the truncation bound (t <= 1), damped solver.
Predicted largest |bias| in efficient-SD units at n, for both rates, n up to 32000."""
import numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
deltas = [0.5, 2.0]
L = pop.law_S("S", KW=12, KM=16); nu0 = L.truth
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
W1w, W2w = L.Ww[0], L.Ww[1]; phi = -2 * W1w * W2w
C = 500 ** 0.2
print(f"C = {C:.3f}: t_n = C n^-r, t(500) = 1 at r = 1/5")
cache = {}
for r in (1 / 5, 1 / 3):
    for n in (500, 2000, 8000, 32000):
        t = C * n ** (-r)
        nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + t * phi)
        est = pop.ipsi_fit(L, nu, deltas); ie = pop.ipsi_effects(est, deltas)
        z = {x: (ie[x] - ie0[x]) / isd[x] * np.sqrt(n / 2000) for x in ie0}
        k = max(z, key=lambda x: abs(z[x]))
        l2 = np.sqrt(np.sum(L.pw * (nu["G"] - L.Gtrue) ** 2))
        print(f"  r={r:.3f} n={n:6d} t={t:.3f} ||g1-g||={l2:.4f} sqrt(n)||g1-g||^2={np.sqrt(n)*l2**2:.3f} largest {k} {z[k]:+.3f}  (passes {est['_iter']})", flush=True)
for t in (1.0,):
    nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + t * phi)
    est = pop.ipsi_fit(L, nu, deltas); ie = pop.ipsi_effects(est, deltas)
    b = max(abs(ie[x] - ie0[x]) / isd[x] for x in ie0)
    print(f"largest bias at the bound-respecting t = 1, n = 2000: {b:.3f} SD; n at which it would reach 0.43 SD with t held fixed: {2000*(0.43/b)**2:.0f}")
