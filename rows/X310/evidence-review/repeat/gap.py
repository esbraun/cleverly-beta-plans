from tests.unit.test_few_folds import _fit,TMLE
for v,b in [(5,1),(2,3)]:
 r=_fit(TMLE,n_folds=v,repeats=b) # seeds 3 and 0
 frozen=r.estimator.refit(r.data,frozen_folds=tuple(d.folds for d in r.repeats))
 for x in (r,frozen):
  c=x.diagnostics.learners(checks=('overfit_gap',),random_state=0)['overfit_gap']
  print(v,c.status,c.reading)
