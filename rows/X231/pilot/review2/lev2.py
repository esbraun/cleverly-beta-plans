import numpy as np,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import level
for nm,sz in (('200x5',[5]*200),('200x10',[10]*200),('200 uneq',[3]*180+[23]*20)):
    r=np.array([level.go(sz,9)['factor'][0] for _ in range(6)]);print(nm,'9 thin rows at random, rho .3: corrected/truth mean,min,max',r.mean().round(3),r.min(),r.max(),flush=True)
