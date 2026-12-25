"""How far above the limit the refused secant steps lie: runaways of trees against logistic C-TMLE draws."""
import sys; mode=sys.argv[1]
from cleverly.longitudinal import hazard as hz
import numpy as np
S=[]; s0=hz._secant_step
def sec(state,inputs,horizons,basis,score,scale,limit):
    out=s0(state,inputs,horizons,basis,score,scale,limit)
    if out is None:
        free=s0(state,inputs,horizons,basis,score,scale,np.inf)
        if free is not None: S.append((hz.walk_loss(free,inputs)-limit)/abs(limit))
    return out
hz._secant_step=sec
if mode=="tree":
    from tests.unit.test_outcome_floor_hazard import tree_fit,risks
    for c,n,seed in ((-5.,1000,836),(-7.,4000,116),*[(-5.,1000,k) for k in range(20)],*[(-6.,3000,k) for k in range(6)]):
        S.clear(); r=tree_fit(c,n,seed); f=next(iter(r.fits.values())).hazard
        print(c,n,seed,"risks",np.round(risks(r),4),"conv",f.converged,"refused",len(S),"excess %s"%(np.round(sorted(S,reverse=True)[:3],6)))
else:
    for k in map(int,sys.argv[2].split(",")):
        S.clear(); sys.argv=["f7c.py",str(k),str(k+1),"400",".01"]; exec(open("f7c.py").read())
        q=np.array(S); print(k,"refused",len(q),"excess quantiles",np.quantile(q,[0,.5,1]) if len(q) else None)
