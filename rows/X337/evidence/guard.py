SLACK=1e-11
import cleverly.longitudinal.hazard as hm
_old=hm._secant_step
def _guarded(state,inputs,horizons,basis,score,scale):
    out=_old(state,inputs,horizons,basis,score,scale)
    if out is None: return None
    a,b=hm.walk_loss(state,inputs),hm.walk_loss(out,inputs)
    return out if b<=a+SLACK*max(1.,abs(a)) else None
hm._secant_step=_guarded
