"""fit_threads (the built-in wrapper) at limit 1 after a user's torch.set_num_threads(4): bits of one small training run."""
import sys,re,torch
from contextlib import nullcontext
sys.path.insert(0,sys.argv[1])
import prototype as proto; from scope_check import Explicit
from cleverly.learners import _threads as u
from cleverly.learners.torch._core import fit_threads
def train():
    g=torch.Generator().manual_seed(0); x=torch.randn(4000,64,generator=g); y=x[:,:1]*.5+torch.randn(4000,1,generator=g)
    w=[torch.randn(64,128,generator=g)/8,torch.randn(128,1,generator=g)/8]; [v.requires_grad_() for v in w]
    for _ in range(50):
        l=((torch.tanh(x@w[0])@w[1]-y)**2).mean(); l.backward()
        with torch.no_grad():
            for v in w: v-=.05*v.grad; v.grad=None
    return (torch.tanh(x@w[0])@w[1]).detach()
def main():
    with u.thread_limit(1), fit_threads(torch): return train()
torch.set_num_threads(1); ref=train()
torch.set_num_threads(4); a=main()
torch.set_num_threads(4); proto.install(); u.refresh_thread_pools(); ex=Explicit()
class T: get_num_threads=staticmethod(torch.get_num_threads); set_num_threads=staticmethod(torch.set_num_threads)
with u.thread_limit(1), ex.enter(T): b=train()
for k,v in (("main",a),("plan",b)): print(k,"equal to one thread:",torch.equal(v,ref),"max difference",float((v-ref).abs().max()))
