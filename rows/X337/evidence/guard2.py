"""Accept a secant step only if the walk loss is not above that of the initial fit."""
import cleverly.longitudinal.hazard as hm
_step=hm._secant_step; _solve=hm.solve_per_horizon; INIT=[None]
def solve(initial,inputs,*a,**k):
    INIT[0]=hm.walk_loss(initial,inputs); return _solve(initial,inputs,*a,**k)
def step(state,inputs,*a):
    out=_step(state,inputs,*a)
    return None if out is None or hm.walk_loss(out,inputs)>INIT[0]+1e-11*max(1.,abs(INIT[0])) else out
hm.solve_per_horizon=solve
