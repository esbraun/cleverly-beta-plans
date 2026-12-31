"""First torch use on a fresh thread inside a native limit."""
import threading
from cleverly.learners import _threads as u
import torch
def on_new(f):
    out=[]; t=threading.Thread(target=lambda: out.append(f())); t.start(); t.join(); return out[0]
c=u._ThreadpoolController()
omp=lambda: [p.num_threads for p in c.lib_controllers if p.user_api=="openmp" and "torch" in p.filepath][0]
def probe():
    with u.thread_limit(1):
        a=omp(); b=torch.get_num_threads(); return dict(omp_before_torch=a,torch=b,omp_after=omp())
print("user never set torch:",on_new(probe))
torch.set_num_threads(4)
print("user set torch to 4 :",on_new(probe))
def cross():
    return torch.get_num_threads()
torch.set_num_threads(3)
print("fresh thread after main sets 3:",on_new(cross))
