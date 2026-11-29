import numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, blocks
L = pop.law_S("S", KW=16, KM=20); nu0 = L.truth
W1w, W2w, W3w = L.Ww
th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
wd = {"A": None, "W1": W1w, "W12": 2 * W1w * W2w, "W3": W3w - .5, "AW1": "AW1"}
for d in wd:
    for k in (-3.0, -2.0, 2.0, 3.0):
        nu = {a: b.copy() for a, b in nu0.items()}
        for a in (0, 1):
            f = (2 * a - 1) * np.ones(L.nw) if d == "A" else ((2 * a - 1) * W1w if d == "AW1" else wd[d])
            nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) + k * f)
        e1 = static_eff(pop.static_fit(L, nu, blocks, ustyle="lemma1"))
        e0 = static_eff(pop.static_fit(L, nu, blocks))
        print(f"q {k:+.1f}*{d:4s}  Lemma-1 u: " + " ".join(f"{(e1[x]-eff[x])/sd[x]:+6.2f}" for x in eff) +
              "   plan u: " + " ".join(f"{(e0[x]-eff[x])/sd[x]:+6.2f}" for x in eff))
