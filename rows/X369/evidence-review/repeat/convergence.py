import numpy as np,pandas as pd,warnings,sys
from sklearn.linear_model import LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
warnings.filterwarnings("ignore")
orig=LTMLE.refit
def check(self,*a,**kw):
    r=orig(self,*a,**kw)
    flags.append(int(not r.converged))
    return r
LTMLE.refit=check
def step(f):
    k=int(f.Y[f.A==1].mean()>f.Y[f.A==0].mean())
    return ModifiedPolicy(str(k),apply=lambda a,h:np.full(len(a),float(k)),policy_kind="known")
p=FittedPolicy("p",fit=step,target="fold_average")
with open("scratch/"+sys.argv[1]+".txt","w",newline="\n") as out:
 for seed in range(369,429):
    rng=np.random.default_rng(seed)
    d=pd.DataFrame(dict(id=np.repeat(np.arange(20),8),W=rng.normal(size=160),A=rng.integers(2,size=160),Y=rng.integers(2,size=160)))
    for n in [0,5]:
        flags=[]
        r=LTMLE([DynamicRegimen("q",(p,))],outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(),n_folds=2,
                **(dict(step_bound=.1,max_iter=n) if n else {}),random_state=0,simultaneous=False,cluster_variance="jackknife"
                ).fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
        e=next(iter(r.estimates.values()))
        print(seed,n,int(r.converged),len(e.jackknife.failed_refits),e.std_error,*flags,file=out,flush=True)
