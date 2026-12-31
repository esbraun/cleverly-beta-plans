"""The plan's explicit adapter (probes/scope_check.py Explicit) inside its native envelope (prototype), on the real torch.
Two workers at limits 2 and 3 overlap; torch starts at 4. argv: base|plan"""
import sys,threading,re
sys.path.insert(0,sys.argv[2])
import torch
from contextlib import contextmanager
from cleverly.learners import _threads as u
from cleverly.learners.torch._core import fit_threads
import prototype as proto
from scope_check import Explicit
from concurrent.futures import ThreadPoolExecutor
class T:
    get_num_threads=staticmethod(torch.get_num_threads); set_num_threads=staticmethod(torch.set_num_threads)
def mkl(): return int(re.search(r"mkl_get_max_threads\(\) : (\d+)",torch.__config__.parallel_info()).group(1))
def new(f):
    o=[]; t=threading.Thread(target=lambda:o.append(f())); t.start(); t.join(); return o[0]
r=lambda:(torch.get_num_threads(),mkl())
torch.set_num_threads(4)
if sys.argv[1]=="fix":
    import fix; fix.install(); fit=u.thread_limit
elif sys.argv[1]=="plan":
    proto.install(); u.refresh_thread_pools(); ex=Explicit()
    @contextmanager
    def fit(n):
        with u.thread_limit(n), ex.enter(T): yield
else:
    @contextmanager
    def fit(n):
        with u.thread_limit(n), fit_threads(torch): yield
print(sys.argv[1],"start main",r(),"fresh",new(r))
a,b,c=[threading.Event() for _ in range(3)]
def first():
    with fit(2): i=r(); a.set(); b.wait(5)
    o=r(); c.set(); return i,o
def second():
    a.wait(5)
    with fit(3): i=r(); b.set(); c.wait(5)
    return i,r()
with ThreadPoolExecutor(2) as e:
    x,y=e.submit(first),e.submit(second); print(" (inside, after) first",x.result(),"second",y.result())
print(" end main",r(),"fresh thread",new(r))
with fit(1): i=r()
print(" serial on main at 1: inside",i,"after",r(),"fresh",new(r))
