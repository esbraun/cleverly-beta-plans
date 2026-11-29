import numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, blocks
L=pop.law_S("S"); nu0=L.truth; W1w=L.Ww[0]
th=pop.static_fit(L,nu0,blocks); eff=static_eff(th); sd=static_sd(L,nu0,th)
nu={a:b.copy() for a,b in nu0.items()}
for a in (0,1): nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])-3*(2*a-1)*W1w)
for us in ("plan","lemma1"):
    e=static_eff(pop.static_fit(L,nu,blocks,ustyle=us)); sdw=static_sd(L,nu,pop.static_fit(L,nu,blocks,ustyle=us))
    print(us," ".join(f"{k}: {(e[k]-eff[k])/sd[k]:+.3f} (ownSD-proxy {(e[k]-eff[k])/sdw[k]:+.3f})" for k in eff))
