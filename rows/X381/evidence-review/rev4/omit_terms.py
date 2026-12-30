from common import *
import inspect,pytest
import test_score_units as t
src=inspect.getsource(ec._pair_lost)
for term,law,seed in [('delta','silent',0),('mean','wrong',0),('SE','cluster',2),('SE','replicates',1)]:
 with pytest.MonkeyPatch.context() as m:
  if term=='delta':m.setattr(ec,'_PAIR_OUTSIDE_BOUND',np.inf)
  else:
   ns=vars(ec).copy()
   exec(src.replace('(abs(mean) + 2.0 * error(lost - mean))','(2.0 * error(lost - mean))' if term=='mean' else 'abs(mean)'),ns)
   m.setattr(ec,'_pair_lost',ns['_pair_lost'])
  run,seen=t.lost_direction(law,seed,m)
  run(1e-11 if law=='silent' else 1e-10)
  print(term,law,seen,'returned instead of raising')
