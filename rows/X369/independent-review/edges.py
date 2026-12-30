from pathlib import Path
import sys, cleverly
t=Path(sys.argv[1])
assert Path(cleverly.__file__).resolve()==(t/'src/cleverly/__init__.py').resolve()
from tests.unit.test_cluster_jackknife_fitted import *
from tests.unit.test_cluster_jackknife_fitted import _module_step
warnings.simplefilter('ignore')
print(t.name)
for key in ['a_policy_with_one_value_per_row_withholds_the_interval',
            'the_held_policies_never_reach_the_stored_estimator',
            'a_round_trip_keeps_the_refits_and_no_held_policies',
            'the_preview_counts_the_calls_of_the_step']:
    try:
        getattr(TestAFittedPolicy(),'test_'+key)()
        print(key,'PASS')
    except Exception as ex: print(key,type(ex).__name__,str(ex)[:90])
if t.name=='tmle':
    calls=[]
    def step(f):
        calls.append(len(f))
        return _module_step(f)
    reg=[DynamicRegimen("p",(1,FittedPolicy("step",fit=step,target="fold_average")))]
    est=LTMLE(reg,**CONTINUOUS,n_folds=5,random_state=0,simultaneous=False,
              treatment_learner=LogisticRegression(),cluster_variance="jackknife",keep_learners=True)
    r=est.fit(fitted_frame(),**FITTED_COLUMNS)
    a=loads(dumps(r))
    print("policies",est._held_policies,r.estimator._held_policies,a.estimator._held_policies,len(calls))
    b=a.estimator.refit(a.data)
    print("later",len(calls),b.estimator._held_policies,record_of(b).failures)
