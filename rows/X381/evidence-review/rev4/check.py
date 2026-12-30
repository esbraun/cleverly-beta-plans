import common,runpy,sys,pytest,inspect
from common import ec
sys.path.append('plans/rows/X381/probes/fourth')
import test_score_units as t
src=inspect.getsource(ec._pair_lost)
for law,seed in [('silent',0),('wrong',0),('noise',0),('cluster',2),('replicates',1),('small',0)]:
 with pytest.MonkeyPatch.context() as m:
  call,seen=t.lost_direction(law,seed,m)
  orig=ec._pair_lost
  def read(*args):
   ns=vars(ec).copy()
   exec(src.replace('(abs(mean) + 2.0 * error(lost - mean)) / own','abs(mean)/own, 2*error(lost-mean)/own'),ns)
   print(law,ns['_pair_lost'](*args))
   return orig(*args)
  m.setattr(ec,'_pair_lost',read)
  try:call(1e-11 if law=='silent' else 1e-10);print('kept')
  except ec.DataError as e:print(str(e)[:60])
runpy.run_path('scratch/probe.py',init_globals={'observe':ec._pair_holds})['ordinary']()
