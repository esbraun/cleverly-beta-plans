"""Two limits of the deletion comparison. No resampling."""
import numpy as np
from cleverly.inference.cluster import influence_variance
from cleverly.inference.influence import make_estimate
from cleverly.inference.results import estimate_covariance
from tests.unit import test_positive_observations as t
from unittest.mock import patch
original=t.LTMLE.fit
def unequal(self,frame,**kwargs):
    frame=frame.copy()
    frame["wt"] *= 1 + frame["cl"]%3
    return original(self,frame,**kwargs)
with patch.object(t.LTMLE,"fit",unequal):
    for extra in [0,80]:
        result=t.fit(extra,mixed=True,cluster=True,q=.85)
        item=next(iter(result.estimates.values()))
        print('extra',extra,item.inference,'mass-free',influence_variance(item.influence_curve,result.data.cluster)**.5,
              'mass-aware',influence_variance(item.influence_curve,result.data.cluster,result.data.weights)**.5,'reported',item.plugin_std_error)
a,b=[make_estimate(k,.5,np.array(ic,float),n=4,positive_count=m,rule_widened=False) for k,ic,m in [('a',[1,-1,0,0],2),('b',[1,1,-2,0],3)]]
for names in (['a','b'],['b','a']):
    print('mixed counts',names,estimate_covariance({'a':a,'b':b},names).diagonal())
