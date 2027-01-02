import sys,inspect,warnings,traceback; sys.path.insert(0,"/home/user/xb")
from tests.unit import test_msm_event_visits as t
from cleverly.longitudinal import estimator as e; from cleverly.inference import results as r, influence as inf
warnings.simplefilter("ignore")
import pytest
def tests():
    return pytest.main(["-q","-x","--no-header","-p","no:cacheprovider","/home/user/xb/tests/unit/test_msm_event_visits.py"])
which=sys.argv[1]
def sub(fn,a,b):
    s=inspect.getsource(fn); s=inspect.cleandoc("\n"+s) if s[0]==" " else s; assert a in s; ns={}
    exec("from __future__ import annotations\n"+s.replace(a,b),fn.__globals__,ns); fn.__code__=ns[fn.__name__].__code__
if which=="replay_rep": sub(e._refit_bound,"replayed = _withhold_visits(replayed, None)","pass")
if which=="level": sub(r.smooth_contrast,"elif not estimate._event_hits:","else:")
if which=="transform": sub(r.transform_estimate,"_event_hits=estimate._event_hits,","")
if which=="ratio": sub(r.ratio_contrast,"not result._event_hits\n        and not complement","not complement")
if which=="stamp":
    o=e._withhold_visits
    e._withhold_visits=lambda est,c:(est if sys._getframe(1).f_code.co_name=="stamp" else o(est,c))
print(which,tests())
