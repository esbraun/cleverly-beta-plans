from tests.unit.test_projection_fold_rank import *
d=frame([1]).assign(wt=1.)
d.loc[FOLDS[1],"wt"]=0.
for cv in [False,True]:
 for a in ['ate','att','atc']:
  try:
   r=fit(d,columns=dict(weights="wt"),targeting_scheme="fold",cv_evaluation=cv,estimands=(a,)).single()
   x=r.estimates[a]
   print(cv,a,x.psi,x.std_error,x.inference,x.support.label,r.cv_targeting.fold_evaluated[a].psi,[k for k in dir(x) if 'ci' in k])
  except Exception as e: print(cv,a,type(e),str(e)[:150])
