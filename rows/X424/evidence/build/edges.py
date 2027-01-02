"""Additional edge tests with no sample generator."""
from unittest.mock import patch
import numpy as np
from cleverly.inference import _hidden as h,results
from tests.unit.test_policy_ratio_interval import _record,_paf
from dataclasses import replace
a=np.ones(2)
for y in (np.array([.5,.5]),np.array([1.,0.])):
    arm=_record(np.zeros(2,int),y,0.)
    n=replace(arm,chances=(np.tile([1.,0.],(2,1)),),response=np.ones((2,2)))
    args=(arm,n,.05,(-4.,1.))
    base=h.observed_variance(*args)
    with patch.object(h,'_risk_moves',wraps=h._risk_moves) as m:
        got=h.observed_variance(*args,ratio=((2,.1,.25,.2*a,.25*a),))
        assert got==base
        assert all(not call.args[0][1].size for call in m.call_args_list)
    print(y,'no ratio move',got)
try:
    results.attributable(_paf()['paf'],arm,n,.1,.25)
except RuntimeError as e:
    assert 'surfaces' in str(e)
else: raise AssertionError
# First fold loses its entire denominator on the zero move. Reject it for both folds.
B=np.array([.25,.1]);O=np.array([.25,.3]);J=np.array([1.,0.])
cuts=h._qualifying_cuts(a,a*np.nan,.05,None)
args=(cuts,np.arange(2),.5*a,J,a,.5*a,np.array([.5,.59]),a,a,0.,B,O,.05)
got=h._ratio_reach(*args)
expected=abs(((B/O)-np.array([.5/.5,.1/.505])).mean())
np.testing.assert_allclose(got,expected,rtol=1e-9,atol=1e-10)
print('joint rejection',got)
for tiny in [1e-200,1e-310]:
    assert h._ratio_reach(*args[:-2],tiny*a,.05)==0
print('overflow and nonfinite changes rejected')
