import warnings
from tests.unit.test_constant_level import _level_pair
from tests.unit.test_policy_ratio_interval import _ratio
from cleverly.estimators.serialize import loads,dumps
with warnings.catch_warnings(record=True) as ws:
 warnings.simplefilter("always")
 f,e=_level_pair()
 for x in [*f.estimates.values(),*loads(dumps(f)).estimates.values(),_ratio(kind='rr'),_ratio(kind='or'),_ratio(kind='rr',complement=True)]:
  print(x.name,x.inference,x.support.label,x.support.reason,x._level_loss,*[float(v).hex() for v in [x.psi,x.variance,x._added,*(x.ci if x.supplies_inference else [])]])
 print([(w.category.__name__,str(w.message)) for w in ws])
