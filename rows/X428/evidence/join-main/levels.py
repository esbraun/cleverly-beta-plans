from tests.unit import test_level_bound as t
from unittest.mock import patch
h=t.h
fn=h.hidden_variance
def omit(*a,**kw):
 kw.pop('level_counts',None)
 return fn(*a,**kw)
for d in [0.,1e-7]:
 with patch.object(h,'hidden_variance',omit):
  try:t.test_full_group(d)
  except AssertionError:print('omit level counts',d,'red')
  else:raise AssertionError
 t.test_full_group(d)
 print(d,'restored green')
