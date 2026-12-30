from tests.unit.test_few_folds import _structural
c=_structural(n_folds=2,repeats=11).check_model() # seeds 3 and 0
r=c.ltmle
print(c.n_splits,c.pvalue,len(r.repeats),r.repeats[0].folds.n_folds)
for name,e in r.estimates.items():
 print(name,e.psi,e.ci,e.pvalue,e.support.label)
try:r.estimator.refit(r.data)
except Exception as e:print(type(e).__name__,str(e)[:40])
