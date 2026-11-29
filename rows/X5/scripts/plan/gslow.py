import numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
from scipy.stats import norm
deltas = [0.5, 2.0]
L = pop.law_S("S"); nu0 = L.truth
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
W1w, W2w = L.Ww[0], L.Ww[1]; phi = -2 * W1w * W2w
C = 2.0 * 500 ** 0.2
print(f"C = {C:.3f}; perturbation logit g + t_n * (-2 W1 W2), t_n = C n^-r")
for r in (1 / 5, 1 / 3):
    for n in (500, 2000, 8000):
        t = C * n ** (-r)
        nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + t * phi)
        l2 = np.sqrt(np.sum(L.pw * (nu["G"] - L.Gtrue) ** 2))
        est = pop.ipsi_fit(L, nu, deltas); ie = pop.ipsi_effects(est, deltas)
        sc = np.sqrt(n / 2000)
        z = {x: (ie[x] - ie0[x]) / isd[x] * sc for x in ie0}
        worst = max(z, key=lambda x: abs(z[x]))
        half = 2.5758 / np.sqrt(1000); lim = 0.25 - half
        pp = norm.cdf((lim - abs(z[worst])) * np.sqrt(1000)) - norm.cdf((-lim - abs(z[worst])) * np.sqrt(1000))
        print(f"  r={r:.3f} n={n:5d} t={t:.3f} ||g1-g||={l2:.4f} n^.5*||g1-g||^2={np.sqrt(n)*l2**2:.3f}  bias/SD(n): " +
              " ".join(f"{x}:{z[x]:+.3f}" for x in z) + f"  worst {worst} P(bias rule passes, R=1000)={pp:.3f}")
