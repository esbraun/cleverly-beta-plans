"""Independent empty-prefix laws, with nonuniform sampling weights and clusters."""
import warnings
import numpy as np
import pandas as pd
from tests.unit.test_policy_ratio_interval import _mar_fit,_direct_mar
warnings.simplefilter("ignore")
for i,p in enumerate((.035,.22,.43)):
 rng=np.random.default_rng([701863207,91,i])
 n=1200
 w=rng.binomial(1,p,n)
 a=rng.binomial(1,.46,n)
 r=rng.binomial(1,np.where(a*w,.00001,.84))
 assert not (a*w*r).any()
 y=rng.binomial(1,.12+.14*w+.09*a)
 d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),wt=1+w))
 for size in (1,3):
  ids=np.arange(n)//size
  f=_mar_fit(d.assign(Z=ids),weights="wt",**({"id":"Z"} if size>1 else {}))
  for k in ("ey1","ate","rr","or"):
   e=f[k]
   direct=_direct_mar(f,k,ids)
   print(p,size,k,e.interval_scale,direct,e._mar.gross,np.isclose(direct,e._mar.gross,rtol=1e-11,atol=1e-11))
