"""TMLE whose outcome learner reads its torch and MKL counts. Limit 1, torch imported late, user set torch to 4.
Every arm has a complete controller, so only the torch behaviour differs. argv: refresh|plan|fix, probes dir"""
import sys,re,warnings
from pathlib import Path
sys.path[:0]=[sys.argv[2],__import__("os").path.dirname(__import__("os").path.abspath(__file__))]
import tests.unit.test_threads_per_fit as t
from cleverly.learners import _threads as u
import joblib
u._controller(); import torch; torch.set_num_threads(4)
def mkl(): return int(re.search(r"mkl_get_max_threads\(\) : (\d+)",torch.__config__.parallel_info()).group(1))
import prototype as proto
if sys.argv[1]=="plan": proto.install()
if sys.argv[1]=="fix":
    import fix; fix.install()
u.refresh_thread_pools()
seen=set()
t._Logged._note=lambda _,s: seen.add((torch.get_num_threads(),mkl()))
def fit(jobs,read,seed=0):
    t._openmp=read; seen.clear()
    est=t._tmle(Path("unused"),.04,threads_per_fit=1,n_jobs=jobs); est.n_folds=5
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=est.fit(t._frame(seed=seed),outcome="Y",treatment="A",covariates=["W1","W2"]).single()
    e=r.estimates["ate"]; return round(e.psi,5),tuple(round(float(c),3) for c in e.ci),sorted(seen)
print(sys.argv[1]); reads=[("torch count",torch.get_num_threads),("mkl count",mkl)]
print("  oracle (count 1)      ",fit(1,lambda:1)[:2])
for k,f in reads: print("  serial, learner reads",k,fit(1,f))
moved=0
for s in range(5):
    with joblib.parallel_backend("threading"): a=fit(2,torch.get_num_threads,s)
    moved+=a[0]!=fit(1,lambda:1,s)[0]
    if s==0: print("  n_jobs=2 on threads, torch count",a)
print("  seeds moved from the oracle, threads:",moved,"of 5; after:",torch.get_num_threads(),mkl())
