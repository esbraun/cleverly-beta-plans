import numpy as np, pop
from pop import ex, lg
deltas = [0.5, 2.0]
L = pop.law_S("S", KW=12, KM=16); nu0 = L.truth
est0 = pop.ipsi_fit(L, nu0, deltas)
W1w, W2w = L.Ww[0], L.Ww[1]; phi = -2 * W1w * W2w
for tg in (True, False):
  for t in (0.025, 0.05, 0.1, 0.2, 0.4):
    nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + t * phi)
    est = pop.ipsi_fit(L, nu, deltas, tilt_g=tg, tol=1e-15)
    b = {x: est[x] - est0[x] for x in est0 if x.startswith("theta")}
    print("tilt" if tg else "notilt", t, " ".join(f"{x}: {b[x]/t**2:+.5f}" for x in b), " (bias/t^2)", f"sc {est['_score']:.0e}")
