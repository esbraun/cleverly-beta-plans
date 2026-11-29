import numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
deltas = [0.5, 2.0]
for v in ("S", "S0"):
    L = pop.law_S(v); nu0 = L.truth
    est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
    W1w, W2w = L.Ww[0], L.Ww[1]
    for k in (1.0, 2.0):
        nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) - k * 2 * W1w * W2w)
        for tg in (True, False):
            est = pop.ipsi_fit(L, nu, deltas, tilt_g=tg); ie = pop.ipsi_effects(est, deltas)
            print(v, f"g logit -{k}*2W1W2", "g tilt" if tg else "no g tilt", " ".join(f"{x}:{(ie[x]-ie0[x])/isd[x]:+.2f}" for x in ie0), f"sc {est['_score']:.0e}")
