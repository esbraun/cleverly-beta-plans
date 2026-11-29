import numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, blocks
import r2_q2c_lib as d
L=pop.law_S("S"); nu0=L.truth
nu={a:b.copy() for a,b in nu0.items()}
for a in (0,1): nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])+2.0*(2*a-1))
for name,f in (("undamped",pop.tilt),("damped",d.damped)):
    def w(off,C,y,wt,iters=200,tol=1e-14,f=f):
        b=f(off,C,y,wt,iters=iters,tol=tol); mu=ex(off+C@b)
        print(f"  {name} tilt ncol={C.shape[1]} |beta|max={np.max(np.abs(b)):.3g} max|score|={np.max(np.abs(C.T@(wt*(y-mu)))):.2e}")
        return b
    pop.tilt=w; pop.static_fit(L,nu,blocks,pwrong=True)
