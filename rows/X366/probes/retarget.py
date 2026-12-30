"""Shares of the 1/V average that skipping would give, and the direct retarget with new weights."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from oracle import *

for cv,ts in ((True,"fold"),(True,"pooled")):
    a=frozen(base,lab,targeting_scheme=ts,cv_evaluation=cv,estimands=("ate",))
    dz=a.data.with_weights(z.wt.to_numpy(),estimated=False)
    try: print(ts, a.estimator.retarget(dz,a.nuisance,estimands=("ate",))[0]["ate"].psi)
    except Exception as x: print("retarget",ts,type(x).__name__,str(x)[:180])
