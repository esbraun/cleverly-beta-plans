import warnings,copy
warnings.filterwarnings("ignore")
from pathlib import Path
from tests.unit.test_few_folds import _fit,_frame,_columns,_estimator,_design_fit,ESTIMATORS,TMLE,random_partition,_FitSplits,np
from cleverly.estimators.serialize import load
def run(name,f):
 try:
  x=f()
  print(name,str(x)[:270])
 except Exception as e: print(name,type(e).__name__,str(e)[:156])
def num(e):
 return tuple(getattr(e,k,None) for k in ('psi','std_error','ci','pvalue')),str(getattr(e,'support',None))[:85]
def first(r): return num(next(iter(r.estimates.values())))
def replay(r,s):
 return first(r.estimator.refit(r.data,frozen_folds=s,frozen_seeds=tuple(range(len(s)))))
from cleverly.validation.refute import BootstrapMeasurementError,EmpiricalInclusionRule
from cleverly.learners import SplitPlan
from tests.unit.test_few_folds import _structural
from cleverly.longitudinal.structural import _FitSplits as Structural
def gap(r):
 c=r.diagnostics.learners(checks=('overfit_gap',),random_state=0)['overfit_gap']
 print('gap',c.status,c.reading[:310],str(c.failures)[:200] if hasattr(c,'failures') else '')
def measurement(r):
 t=r.diagnostics.refute(estimand='ate',tests=('bootstrap_measurement_error',),bootstrap_measurement_error=BootstrapMeasurementError(('W',)),measurement_error_rule=EmpiricalInclusionRule(alpha=.5,minimum_draws=4),n_replicates=4,random_state=3).tests[0]
 print('measurement',t.empirical_pvalue,t.scope_sentence,t.passed)
def checks(k,b):
 r=_fit(TMLE,n_folds=k,repeats=b)
 f=tuple(i.folds for i in r.repeats)
 ref=r.estimator.refit(r.data,frozen_folds=f)
 for x in [r,ref]:
  gap(x)
  run('measurement',lambda:measurement(x))
  run('subset',lambda:x.diagnostics.refute(estimand='ate',tests=('subset',),n_replicates=3,random_state=3).tests[0])
for v,b in [(5,1),(2,3)]:run((v,b),lambda:checks(v,b))
for k in (2,3,4):
 split=random_partition(240,k,seed=1)
 run('plan',lambda:first(_fit(TMLE,n_folds=k,split_plan=SplitPlan.from_folds([split]))))
r=_fit(TMLE,n_folds=2,cv_evaluation=True,targeting_scheme='fold')
print('pooled',num(r.cv_targeting.pooled['ate']))
r=_structural(n_folds=5)
for s in [(split,),_FitSplits((split,)),Structural((split,))]:
 run(type(s).__module__,lambda:replay(r,s))

