from common import *
import traceback
for name in sys.argv[2:]:
 print(name,flush=True)
 old=getattr(ec,'_pair_lost',None)
 try:
    sys.modules.pop('edge',None);sys.modules.pop('signalprobe',None)
    runpy.run_path('scratch/'+name+'.py',run_name='__main__')
 except BaseException:traceback.print_exc()
 finally:
    if old:ec._pair_lost=old
