import tests.unit.test_threads_per_fit as t,sys,pathlib
from cleverly.learners import _threads as u
from threadpoolctl import threadpool_info
print('already', 'torch' in sys.modules)
c=u._controller()
import torch
torch.set_num_threads(4)
def count(): return torch.get_num_threads()
def pools(): return [(p['prefix'],p['num_threads']) for p in threadpool_info() if p['user_api']=='openmp']
for fresh in [0,1,2]:
 if fresh==1:u._CONTROLLER=u._ThreadpoolController()
 if fresh==2:u.refresh_thread_pools()
 seen=[]
 def spy():
  seen.append((count(),str(pools())))
  return count()
 t._openmp=spy
 r=t._fit(t._tmle(pathlib.Path('tmp/nlog'),shift=.04,threads_per_fit=2,n_jobs=1)).single()
 print(fresh,set(seen),count(),r.estimates['ate'].psi)

