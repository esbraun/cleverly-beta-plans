from common import *
import signalprobe as sp
with pytest.MonkeyPatch.context() as m:
 m.setattr(ec,'_pair_lost',inspect.getclosurevars(ec._pair_lost).nonlocals['raw'])
 for name in ['sign','above']:
    runpy.run_path('scratch/'+name+'.py',run_name='__main__')
