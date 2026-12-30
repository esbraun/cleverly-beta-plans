"""A working model under fold targeting: status and variance with and without the rows of weight 0."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from oracle import *
from oracle import base,lab,z,keep
kw=msm(additive=True)
rng=np.random.default_rng(1); z2=base.copy(); z2.loc[rng.permutation(N)[:60],"wt"]=0.; k2=(z2.wt>0).to_numpy()
for nm,zz,kk in (("fold",z,keep),("scattered",z2,k2)):
  for ts in ("pooled","fold"):
    for tag,r in (("with",frozen(zz,lab,targeting_scheme=ts,**kw)),("without",frozen(zz[kk].reset_index(drop=True),lab[kk],targeting_scheme=ts,**kw))):
        print(nm,ts,tag,[(e.inference,round(e.variance,7)) for e in r.estimates.values()])
