"""A learner that imports torch inside its own fit. The same estimator call twice. argv: base|plan|fix, probes dir"""
import sys,warnings
from pathlib import Path
sys.path[:0]=[sys.argv[2],__import__("os").path.dirname(__import__("os").path.abspath(__file__))]
import tests.unit.test_threads_per_fit as t
from cleverly.learners import _threads as u
if sys.argv[1]!="base":
    import prototype as proto
    if sys.argv[1]=="plan": proto.install()
    else:
        import fix; fix.install()
    u.refresh_thread_pools()
seen=[]
def read():
    import torch
    seen.append(torch.get_num_threads()); return seen[-1]
t._Logged._note=lambda *_: None; t._openmp=read
assert "torch" not in sys.modules
moved=0
for call in (1,2):
    seen.clear(); est=t._tmle(Path("unused"),.04,threads_per_fit=1,n_jobs=1); est.n_folds=5
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=est.fit(t._frame(seed=0),outcome="Y",treatment="A",covariates=["W1","W2"]).single()
    e=r.estimates["ate"]; print(sys.argv[1],"call",call,round(e.psi,5),[round(float(c),3) for c in e.ci],"counts",seen)
