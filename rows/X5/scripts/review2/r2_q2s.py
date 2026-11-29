import numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, blocks
import r2_q2c_lib as d
L=pop.law_S("S"); nu0=L.truth
th=pop.static_fit(L,nu0,blocks); eff=static_eff(th); sd=static_sd(L,nu0,th)
nu={a:b.copy() for a,b in nu0.items()}
for a in (0,1): nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])+2.0*(2*a-1))
for name,f in (("undamped",pop.tilt),("damped",d.damped)):
    pop.tilt=f
    for pk in (False,True):
        e=static_eff(pop.static_fit(L,nu,blocks,pwrong=pk))
        print(name,"q2"+("+p2" if pk else ""), " ".join(f"{k} {(e[k]-eff[k])/sd[k]:+.3f}" for k in eff))
