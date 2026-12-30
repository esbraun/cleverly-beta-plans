from tests.unit.test_few_folds import _fit,TMLE
for k in (2,3,4,5):
 r=_fit(TMLE,n_folds=k,repeats=3) # data seed 3, fit seed 0
 for e in (r['ate'],r.estimator.retarget(r.data,r.nuisance,estimands=['ate'])[0]['ate']):
  print(k,*(round(float(x),6) for x in (e.psi,e.std_error,*e.ci,e.pvalue)),e.support.label,e.support.reason[:50])
