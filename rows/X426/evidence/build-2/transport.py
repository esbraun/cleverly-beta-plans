import numpy as np
import pandas as pd
from routes import equal
from tests.unit.test_policy_ratio_interval import Transform,transform_estimate,_mar_fit
from cleverly.estimators.serialize import loads,dumps
from unittest.mock import patch
from cleverly.inference import _hidden as h
rng=np.random.default_rng([701863207,91,0])
n=1200
w=rng.binomial(1,.035,n)
a=rng.binomial(1,.46,n)
r=rng.binomial(1,np.where(a*w,.00001,.84))
y=rng.binomial(1,.12+.14*w+.09*a)
d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),wt=1+w,Z=np.arange(n)//3))
for opts in ({},{"id":"Z"}):
 for repeats in (1,3):
  def fit():
   return _mar_fit(d,("ey1","ey0","ate"),weights="wt",repeats=repeats,**opts)
  f=fit()
  with patch.object(h,"_mar_nonratio_reach",lambda responder,*args:responder**2):
   old=fit()
  saved=loads(dumps(f))
  for name in ("ey1","ate"):
   e=f[name]
   equal(saved[name].ci,e.ci)
   print(opts,repeats,name,e.std_error,old[name].std_error)
   assert e.std_error>=old[name].std_error-1e-12
   for part in f.repeats:
    source=part.estimates[name]
    transform=Transform.log() if name=="ey1" else Transform("ten",lambda x:10*x,lambda x:x/10,lambda x:10.)
    factor=(1/source.psi)**2 if name=="ey1" else 100.
    mapped=transform_estimate(source,transform,cluster=f.data.cluster)
    equal(mapped._mar.gross,source._mar.gross*factor)
    equal(mapped._added,source._added*factor)
    replay,_=f.estimator.retarget(f.data,part.nuisance,estimands=f.config.estimands)
    equal(replay[name]._added,source._added)
  equal(f.estimator._bootstrap_point_estimates(f.data,None,f.config.estimands)["ate"],old.estimator._bootstrap_point_estimates(old.data,None,old.config.estimands)["ate"])
print("PASS")
