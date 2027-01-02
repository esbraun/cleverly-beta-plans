"""Run on each checkout. Include both arms of every shown contrast."""
import hashlib
import numpy as np
from tests.unit import test_positive_observations as t
class Unequal(t.LTMLE):
    def fit(self,frame,**kw):
        f=frame.copy()
        f['wt']*=np.random.default_rng(5).uniform(.3,3,len(f)//4+1)[f['cl']]
        return super().fit(f,**kw)
def describe(e):
    return (e.psi,e.variance,e.reference_df,e.inference,e.support.label,e.influence_curve.tobytes(),e.ci if e.supplies_inference else None,tuple(describe(x) for x in (e.components or ())))
for mixed in (False,True):
    for count in (0,80):
        fit=t.fit(count,engine=Unequal,mixed=mixed,cluster=True,q=.85,ordinary=not mixed)
        for name,e in fit.estimates.items():
            h=hashlib.sha256(repr(describe(e)).encode()).hexdigest()
            print(count,name,e.inference,'shown' if e.supplies_inference else 'withheld',e.plugin_std_error,h)
