import numpy as np, pop
from pop import ex, lg
deltas=[0.5,2.0]
L=pop.law_S("S"); nu0=L.truth
e0=pop.ipsi_effects(pop.ipsi_fit(L,nu0,deltas),deltas)
W1w,W2w=L.Ww[0],L.Ww[1]; phi=-2*W1w*W2w
for t in (0.05,0.1,0.2,0.35,0.55,0.87):
    nu={a:b.copy() for a,b in nu0.items()}; nu["G"]=ex(lg(nu0["G"])+t*phi)
    e=pop.ipsi_effects(pop.ipsi_fit(L,nu,deltas,tol=1e-15),deltas)
    print(f"t={t:.2f} "+" ".join(f"{k}: b/t^2 {(e[k]-e0[k])/t**2:+.5f}" for k in ("te[0.5]","te[2.0]")))
