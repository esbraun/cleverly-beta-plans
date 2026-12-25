"""Relative excess of each secant step over the limit when the step is taken anyway below 1e-2."""
import sys
from cleverly.longitudinal import hazard as hzm
import numpy as np
S=[]; s0=hzm._secant_step
def sec(state,inputs,horizons,basis,score,scale,limit):
    free=s0(state,inputs,horizons,basis,score,scale,np.inf)
    if free is None: return None
    x=(hzm.walk_loss(free,inputs)-limit)/abs(limit)
    if x>0: S.append((x,float(abs(limit))))
    return None if x>1e-2 else free
hzm._secant_step=sec
a=sys.argv[1:]
for cfg in (("0","14","400",".01"),("20","30","400",".03"),("40","46","1500",".003"),("50","53","6000",".005")):
    S.clear(); sys.argv=["f7c.py",*cfg]; exec(open("f7c.py").read())
    q=np.array([x for x,_ in S]); print("##",cfg,"above the limit",len(q),"quantiles",np.quantile(q,[0,.5,.9,1]) if len(q) else None)
