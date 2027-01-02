"""Run with both source and test roots on PYTHONPATH. Each patch lasts one test."""
import inspect
import warnings
from unittest.mock import patch
from cleverly.inference import _hidden as h
from tests.unit import test_policy_ratio_interval as t

warnings.simplefilter("ignore")
checks = [
    ("initial", "_mar_bound", "F = x.fitted[:, j if first.response is None else 0]", "F = prediction[:, j]", "rr"),
    ("fitted chance", "_mar_bound", "J = g if second.response is None else own.astype(float)", "J = g", "nat"),
    ("omit missing", "_mar_bound", "use = (mass > 0) & node.active", "use = (mass > 0) & node.active & np.isfinite(p.outcome)", "rr"),
    ("one side", "_mar_bound", "J = g if second.response is None else own.astype(float)", "J = np.zeros_like(g)", "nat"),
    ("gradient", "_mar_bound", "noise(i, r)", "noise(s, t)", "rr"),
    ("cross term", "_mar_reach", "(change + noise) ** 2", "(change**2 + noise**2)", "arithmetic"),
    ("credit", "_mar_bound", "best / z**2 - credit", "best / z**2", "rr"),
    ("pole equality", "_mar_guard", "valid &= new > 8", "valid &= new >= 8", "arithmetic"),
    ("unit count", "_qualifying_cuts", "if units is not None:", "if False:", "prefixes"),
    ("fold composition", "_mar_pool", "_mar_average(x)[..., None]", "x[..., :1]", "signed_folds"),
]
for label, name, old, new, test in checks:
    fn=getattr(h,name)
    src=inspect.getsource(fn)
    assert src.count(old)==1
    namespace={}
    exec("from __future__ import annotations\n"+src.replace(old,new),vars(h),namespace)
    def run():
        if test in ("rr","nat"):
            t.test_mar_direct(test,False)
        else:
            getattr(t,"test_mar_"+test)()
    run()
    with patch.object(h,name,namespace[name]):
        try:
            run()
        except AssertionError:
            print(label,test,"failed as expected",flush=True)
        else:
            raise AssertionError(label)
    assert getattr(h,name) is fn
    run()
print("Restored all functions and passed each test.")
for kind in ("level", "difference"):
    def check():
        t.test_empty_linear_reach(kind,False)
    original=h._mar_nonratio_reach
    def dropped(responder,empty,d,z,s,moved):
        return original(responder,empty,d,z,s,moved)-2*d*z*moved*empty
    check()
    with patch.object(h,"_mar_nonratio_reach",dropped):
        try:check()
        except AssertionError:print(kind,"cross term red")
        else:raise AssertionError(kind)
    assert h._mar_nonratio_reach is original
    check()
    print(kind,"restored green")
