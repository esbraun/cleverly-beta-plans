"""Separate branch mutations with live mean, difference and inward-logit witnesses."""
from unittest.mock import patch
import inspect
import warnings
from cleverly.inference import _hidden as h
from tests.unit import test_policy_ratio_interval as tests
warnings.simplefilter("ignore")
fn=h._mar_bound
source=inspect.getsource(fn)
for label,old,new,run in [
 ("mean only","reach = _mar_nonratio_reach(responder, empty, d, z, baseline, moved)",'reach = _mar_nonratio_reach(responder, empty, d, z, baseline, moved) - (2*d*z*moved*empty if kind=="level" else 0)',lambda:tests.test_mar_direct("ey1",False)),
 ("difference only","reach = _mar_nonratio_reach(responder, empty, d, z, baseline, moved)",'reach = _mar_nonratio_reach(responder, empty, d, z, baseline, moved) - (2*d*z*moved*empty if kind=="difference" else 0)',lambda:tests.test_empty_linear_reach("difference",False)),
 ("keep original gradient","moved[valid] *=","moved[valid] *= 1 + 0 *",tests.test_empty_interior_logit_reach),
 ("larger raw move","d = np.where(valid, delta, d)","d = responder",tests.test_empty_interior_logit_reach),
 ("subtract noise","d, z, baseline, moved)","d, z, baseline, -moved)",lambda:tests.test_empty_linear_reach("level",True)),
]:
 assert source.count(old)==1
 ns={}
 exec("from __future__ import annotations\n"+source.replace(old,new),vars(h),ns)
 run()
 with patch.object(h,"_mar_bound",ns["_mar_bound"]):
  try:run()
  except AssertionError:print(label,"red")
  else:raise AssertionError(label)
 assert fn is h._mar_bound
 run()
 print(label,"restored green")
