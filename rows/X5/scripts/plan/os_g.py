import numpy as np, pop
from pop import ex, lg
from lawS import ipsi_sd
deltas = [0.5, 2.0]
L = pop.law_S("S", KW=10, KM=12); nu0 = L.truth
est0 = pop.ipsi_fit(L, nu0, deltas); isd = ipsi_sd(L, nu0, est0, deltas)
W1w, W2w = L.Ww[0], L.Ww[1]
for k in (1.0, 2.0):
    nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + k * 2 * W1w * W2w)
    zero = {x: 0.0 for x in est0 if x.startswith("theta")}
    D = pop.ipsi_eif(L, nu, deltas, zero)
    os = {x: pop.onestep_bias(L, nu, *D[x]) - est0[x] for x in zero}
    est = pop.ipsi_fit(L, nu, deltas)
    print(k, "one-step bias/SD", {x: round(os[x] / isd[x], 2) for x in os})
    print(k, "TMLE bias/SD    ", {x: round((est[x] - est0[x]) / isd[x], 2) for x in os})
    print(k, "plug-in g error: mean|g1-g| =", round(float(np.sum(L.pw * abs(nu['G'] - L.Gtrue))), 3))
