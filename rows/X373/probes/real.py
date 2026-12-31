"""Fresh interpreter with CPU torch. Run once on base, then on candidate."""
from repro import *
import threadpoolctl
assert "torch" not in sys.modules
u._controller()
import torch

def pools():
    return {p["filepath"]:p["num_threads"] for p in threadpoolctl.threadpool_info()
            if p["user_api"] in ("openmp","blas")}

saved=torch.get_num_threads()
try:
    torch.set_num_threads(4)
    before=pools()
    print(torch.__version__,threadpoolctl.__version__,torch.get_num_threads(),list(before.values()))
    rows=[]
    for refresh in (False,True):
        if refresh: u.refresh_thread_pools()
        seen=[]
        t._Logged._note=lambda _,step: seen.append((step,torch.get_num_threads(),pools()))
        t._openmp=torch.get_num_threads
        r,w=fit(1)
        e=r.estimates["ate"]
        print(refresh,{(step,n,tuple(ps.values())) for step,n,ps in seen},e.psi,e.ci,w)
        assert torch.get_num_threads()==4 and pools()==before
        rows.append((seen,(e.psi,e.variance,e.ci)))
    for seen,_ in rows:
        assert {s for s,_,_ in seen}=={"fit","predict"}
        assert all(n==1 and ps and all(v==1 for v in ps.values()) for _,n,ps in seen)
    assert rows[0][1]==rows[1][1]
finally:
    torch.set_num_threads(saved)
