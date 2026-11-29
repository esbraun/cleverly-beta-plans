import numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, blocks
L = pop.law_S("S", KW=10, KM=12); nu0 = L.truth
th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
W1w = L.Ww[0]; M2 = L.M[1]
for kq in (0, -2.0):
  for kb in (1.5, 2.0, 2.5, 3.0):
    nu = {a: b.copy() for a, b in nu0.items()}
    for a in (0, 1):
        nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) + kq * W1w)
        for z in (0, 1): nu["B"][:, a, z] = ex(lg(nu0["B"][:, a, z]) + kb * (M2 - .7))
    t, du, parts, Qt, Bt = pop.static_fit(L, nu, blocks, return_parts=True)
    e = static_eff(t)
    # check b-score
    print(kq, kb, {k: round((e[k]-eff[k])/sd[k], 2) for k in e}, "min/max Bt", Bt.min(), Bt.max())
