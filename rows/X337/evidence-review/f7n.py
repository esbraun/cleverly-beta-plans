"""Why the fallback runs: secant steps the likelihood limit refuses, and what the fallback does."""
import sys; A=sys.argv[1:]; sys.argv=["f7.py",A[0],"400",A[1]]
from cleverly.longitudinal import hazard as hz
import numpy as np
N=[];S=[]
o=hz._newton
def n(state,inputs,*a,**k):
    e=o(state,inputs,*a,**k); N.append((np.abs(e).max(),)); return e
hz._newton=n
if hasattr(hz,"loss_limit"):
    s0=hz._secant_step
    def sec(state,inputs,horizons,basis,score,scale,limit):
        out=s0(state,inputs,horizons,basis,score,scale,limit)
        if out is None:
            free=s0(state,inputs,horizons,basis,score,scale,np.inf)
            S.append((None if free is None else (hz.walk_loss(free,inputs)-limit), limit, float(np.abs(score/scale).max()), hz.walk_loss(state,inputs)-limit))
        return out
    hz._secant_step=sec
exec(open("f7.py").read())
print("newton calls",len(N),"refused",len(S)); print(*S[:12],sep="\n")
