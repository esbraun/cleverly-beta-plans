"""A learner that sets torch's count itself in fit (its own n_threads). threads_per_fit=1. What does each later predict get?
argv: label. The controller knows torch's pool in every arm."""
import sys,os,warnings,re
from pathlib import Path
import tests.unit.test_threads_per_fit as t
from cleverly.learners import _threads as u
import torch; torch.set_num_threads(4); u.refresh_thread_pools()
seen=[]
def mkl(): return int(re.search(r"mkl_get_max_threads\(\) : (\d+)",torch.__config__.parallel_info()).group(1))
class Learner(t.SpyRegressor):
    def fit(self,X,y,sample_weight=None):
        seen.append(("fit",torch.get_num_threads(),mkl())); self.model_=t.LinearRegression().fit(X,y,sample_weight=sample_weight)
        torch.set_num_threads(4); return self
    def predict(self,X):
        n=FORCE or torch.get_num_threads(); seen.append(("predict",n,mkl())); return self.model_.predict(X)+.04*n
def run(seed):
    seen.clear(); est=t._tmle(Path(os.devnull),.04,threads_per_fit=1,n_jobs=1); est.n_folds=5
    est.outcome_learner=Learner("",.04)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        e=est.fit(t._frame(seed=seed),outcome="Y",treatment="A",covariates=["W1","W2"]).single().estimates["ate"]
    return e.psi,[round(float(c),3) for c in e.ci]
moved=0
for s in range(5):
    FORCE=1; ref=run(s); FORCE=None; got=run(s); moved+=got!=ref
    if s==0: print(sys.argv[1],"right",round(ref[0],5),ref[1],"got",round(got[0],5),got[1],sorted(set(seen)))
print(sys.argv[1],"seeds that miss:",moved,"of 5; after",torch.get_num_threads())
