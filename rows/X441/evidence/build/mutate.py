"""Run from the library root. Mutations live only in the imported module."""
import inspect, warnings
from unittest.mock import patch
from cleverly.inference import _hidden as h
from tests.unit import test_policy_ratio_interval as t
warnings.simplefilter('ignore')
b=h._mar_bound
for fun,old,new,test in [
(h._empty_radius,'+ ndtr((-shift','- ndtr((-shift',t.test_empty_radius),
(b,'- np.square(baseline)','+ np.square(baseline)',t.test_empty_risk_mirror),
(b,'max(free, best','max(free-credit, best',t.test_empty_risk_mirror),
(b,'moved[valid] *=','moved[valid] += 0 *',t.test_empty_risk_mirror),
(b,'F = x.fitted','F = prediction',lambda:t.test_empty_fold_units(True)),
(b,'mass > 0','mass >= 0',lambda:t.test_empty_fold_units(True)),
(h._mar_average,'rows = x.reshape','rows = abs(x).reshape',t.test_mar_signed_folds),
(b,'_cluster_credit(curve, units)','_cluster_credit(curve, np.arange(len(curve)))',lambda:t.test_empty_fold_units(True)),
]:
    test()
    src=inspect.getsource(fun)
    assert src.count(old)==1
    scope={}
    exec("from __future__ import annotations\n"+src.replace(old,new).replace("(w > 0)", "(w >= 0)" if old=="mass > 0" else "(w > 0)"),vars(h),scope)
    with patch.object(h,fun.__name__,scope[fun.__name__]):
        try:test()
        except AssertionError:print('killed',old,'->',new,flush=True)
        else:raise RuntimeError(old)
    assert getattr(h,fun.__name__) is fun
