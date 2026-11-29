"""Rev 3, M2: can any g_slow ladder separate the rates?  t_n = t0 (n/500)^-r with the largest t0
that keeps g inside the truncation bound 5/(sqrt(n) log n) at n = 500 (the ladder's widest g).
Predicted largest |bias| in efficient-SD units at n, both rates, n = 500 * 4^k up to 2,048,000,
and the first n at which r = 1/5 reaches 0.43 (and 0.38) while r = 1/3 stays at or below 0.10."""
import os, numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
deltas = [0.5, 2.0]
L = pop.law_S("S", KW=12, KM=16); nu0 = L.truth
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
W1w, W2w = L.Ww[0], L.Ww[1]; phi = -2 * W1w * W2w
bnd = lambda n: 5 / (np.sqrt(n) * np.log(n))
def tbound(n):
    tm = 0.0
    for t0 in np.arange(0.05, 2.01, 0.05):
        G = ex(lg(nu0["G"]) + t0 * phi)
        if min(G.min(), 1 - G.max()) < bnd(n):
            break
        tm = t0
    return tm
for n in (500, 2000, 8000, 32000):
    print(f"largest t inside the bound {bnd(n):.4f} at n={n}: {tbound(n):.2f}")
import os
tmax = float(os.environ.get("GS_T0", tbound(500)))  # rev 4: 0.84, the limit on the continuous W support (r3_g1range.py)
G = ex(lg(nu0["G"]) + tmax * phi)
print(f"largest t0 inside the bound at n=500 ({bnd(500):.4f}): {tmax:.2f}, g in [{G.min():.4f}, {G.max():.4f}]")
for r in (1 / 5, 1 / 3):
    for k in range(8):
        n = 500 * 4 ** k; t = tmax * (n / 500) ** (-r)
        nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + t * phi)
        est = pop.ipsi_fit(L, nu, deltas); ie = pop.ipsi_effects(est, deltas)
        z = {x: (ie[x] - ie0[x]) / isd[x] * np.sqrt(n / 2000) for x in ie0}
        kk = max(z, key=lambda x: abs(z[x]))
        print(f"  r={r:.3f} n={n:8d} t={t:.3f} largest {kk} {z[kk]:+.3f} (passes {est['_iter']}, score {est['_score']:.0e})", flush=True)
