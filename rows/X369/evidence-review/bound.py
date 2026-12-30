import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
def one(a,h): return np.ones(len(a))
def step(f): return ModifiedPolicy("one",apply=one,policy_kind="known")
orig=LTMLE.refit
def check(self,*a,**kw):
    r=orig(self,*a,**kw)
    flags.append(r.converged)
    return r
LTMLE.refit=check
p=FittedPolicy("p",fit=step,target="fold_average")
for seed in [369,370]:
    rng=np.random.default_rng(seed)
    d=pd.DataFrame(dict(id=np.repeat(np.arange(10),10),W=rng.normal(size=100),
                        A=rng.integers(2,size=100),Y=rng.integers(2,size=100)))
    for n in [5,10,20]:
        flags=[]
        with warnings.catch_warnings(record=True) as w:
            r=LTMLE([DynamicRegimen("q",(p,))],outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(),n_folds=2,
                step_bound=.1,max_iter=n,random_state=0,simultaneous=False,cluster_variance="jackknife"
                ).fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
        e=next(iter(r.estimates.values()))
        print(seed,n,r.converged,flags.count(False),len(e.jackknife.failed_refits),
              round(e.std_error,7),sum("converg" in str(m.message) for m in w),flush=True)
