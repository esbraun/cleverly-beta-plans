"""Check both orders of the orthogonal cutoff fixture in all review units."""
import numpy as np
from cleverly.inference import make_estimate
from cleverly.inference.results import linear_functional
from tests.unit.test_restricted_mean_estimand import _same_units

u=np.tile([1.,-1.,1.,-1.],10)
v=np.tile([1.,1.,-1.,-1.],10)
for rho in (.29,.3,.31):
    arms={key:make_estimate(key,risk,curve,n=40,scale="level",rule_widened=False,bounds=(0.,1.))
          for key,risk,curve in (("a",.4,u),("b",.2,rho*u+np.sqrt(1-rho*rho)*v))}
    for order in (1,-1):
        def read(d):
            return linear_functional(arms,dict([("a",d),("b",-d)][::order]),n=40,name="gain",scale="difference")
        unit=read(1.)
        spacings=(7.,1/7,365.25,.1,3.,60.,1e-17,1e17,*range(2,41))
        for d in spacings:
            _same_units(unit,read(d),d)
        print(rho,order,unit.interval_scale,len(spacings),'passed')
