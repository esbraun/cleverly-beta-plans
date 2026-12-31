from pathlib import Path
import sys, cleverly
t=Path(sys.argv[1])
assert Path(cleverly.__file__).resolve()==(t/'src/cleverly/__init__.py').resolve()
from tests.unit.test_cluster_jackknife_fitted import *
from tests.unit.test_cluster_jackknife_fitted import _module_step
warnings.simplefilter('ignore')
print(t.name)

import builtins
builtins._calls369=[]
def step(f):
    import builtins
    builtins._calls369.append(len(f))
    return _module_step(f)
reg=[DynamicRegimen("p",(1,FittedPolicy("step",fit=step,target="fold_average")))]
est=LTMLE(reg,**CONTINUOUS,n_folds=5,random_state=0,simultaneous=False,
          treatment_learner=LogisticRegression(),cluster_variance="jackknife",keep_learners=True)
r=est.fit(fitted_frame(),**FITTED_COLUMNS)
a=loads(dumps(r))
print("policies",est._held_policies,r.estimator._held_policies,a.estimator._held_policies,len(builtins._calls369))
b=a.estimator.refit(a.data)
print("later",len(builtins._calls369),b.estimator._held_policies,record_of(b).failures)
for rr in (r,a,b):
    x=next(iter(rr.estimates.values()))
    print(x.psi,x.std_error,x.support.reason.count(POLICY_TIE),rr.repeats[0].estimates[x.name].support.reason.count(POLICY_TIE))
import runpy,traceback
try: runpy.run_path("scratch/point.py")
except Exception: traceback.print_exc()
try: runpy.run_path("scratch/pool.py")
except Exception: traceback.print_exc()
