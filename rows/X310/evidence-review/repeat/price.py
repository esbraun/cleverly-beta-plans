import warnings
warnings.filterwarnings("ignore")
from tests.unit.test_few_folds import _fit, ESTIMATORS,random_partition
for kind in ESTIMATORS[:2]:
 r=_fit(kind,n_folds=2,repeats=3)
 f=tuple(random_partition(240,2,seed=i) for i in (1,2,3))
 ref=r.estimator.refit(r.data,frozen_folds=f,frozen_seeds=(7,7,7))
 print(kind.__name__, [d.seed for d in ref.repeats])
 for plan in [True,False]:
  try:
   x=ref.diagnostics.learners(checks=('drift',),random_state=0,plan_only=plan)['drift']
   print(x.status,str(x.reading)[:120])
   print([(k,str(getattr(x,k))[:350]) for k in dir(x) if 'price' in k or 'cost' in k or 'plan' in k])
  except Exception as e: print(type(e).__name__,str(e)[:140])

