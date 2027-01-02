from dataclasses import replace
import numpy as np
from tests.unit.test_correlated_contrast_interval import _record
from cleverly.inference import _hidden as h
z=h.reference_quantile(.05)
for sizes in ((1,1),(3,4)):
    n=sum(sizes)
    g=np.tile([.01,.99],(n,1))
    arm=_record(np.ones(n,int),np.full(n,np.nan),1.,g=g[:,1])
    natural=replace(arm,chances=(g,),response=np.ones_like(g))
    ratio=tuple((m,b,o,np.full(m,b),np.full(m,o)) for m,b,o in zip(sizes,[.6,.3],[.2,.5]))
    curve=np.repeat(np.array([.3,-.1])/sizes,sizes)
    units=np.zeros(n,int)
    result=h.observed_variance(arm,natural,.05,(-1.,1.),ratio=ratio,grouped=(units,(np.zeros(n),curve)),fraction=False)
    expected=(.01**2+.1**2+2*z*.1*.1)/z**2
    np.testing.assert_allclose(result,expected,atol=1e-14,rtol=0)
    print(sizes,result,expected)
