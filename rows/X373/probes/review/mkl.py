"""Does a native limit reach torch's matmul after torch.set_num_threads, and does skipping the torch setter matter?"""
import sys,time,threading,re
from cleverly.learners import _threads as u
from cleverly.learners.torch._core import fit_threads
early = sys.argv[1]=="early"
if not early: u._controller()
import torch
def mkl(): return int(re.search(r"mkl_get_max_threads\(\) : (\d+)",torch.__config__.parallel_info()).group(1))
x=torch.randn(1500,1500,generator=torch.Generator().manual_seed(0))
def load():
    a,c=time.perf_counter(),time.process_time()
    for _ in range(8): y=x@x
    return round((time.process_time()-c)/(time.perf_counter()-a),2)
def show(k): print(f"{k:42s} torch={torch.get_num_threads()} mkl={mkl()} cores used by matmul={load()}")
show("no limit, user never set torch")
u.refresh_thread_pools()
with u.thread_limit(1): show("native limit 1, user never set torch")
torch.set_num_threads(4)
show("after user torch.set_num_threads(4)")
with u.thread_limit(1): show("native limit 1 (plan: setter skipped)")
with u.thread_limit(1):
    with fit_threads(torch): show("native limit 1 + main's fit_threads")
show("after")
