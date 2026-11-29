import sys, numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
pop.GITER = int(sys.argv[2])
deltas = [float(x) for x in sys.argv[1].split(",")]
L = pop.law_S("S", KW=10, KM=12); nu0 = L.truth
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
W1w, W2w = L.Ww[0], L.Ww[1]
for k in (1.0, 2.0, 3.0):
    for d, f in (("W12", 2 * W1w * W2w), ("W1", W1w)):
        nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + k * f)
        try:
            est = pop.ipsi_fit(L, nu, deltas); ie = pop.ipsi_effects(est, deltas)
            print(k, d, " ".join(f"{x}:{(ie[x]-ie0[x])/isd[x]:+.2f}" for x in ie0), f"it {est['_iter']} sc {est['_score']:.0e}")
        except Exception as e:
            print(k, d, "failed", e)
