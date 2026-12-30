from common import *
exec(open('scratch/proj.py').read().split('def one')[0])
lab=random_partition(n,5,seed=0).assignment
w=r.uniform(.5,2,n)*(lab!=0)
for target in [('ate','att','atc','par'),None]:
 opts=dict(msm=model) if target is None else {}
 for j in [0,1]:
  keep=lab>=j
  with warnings.catch_warnings(record=True) as logs:
   warnings.simplefilter('always')
   b=fit(d.assign(w=w)[keep].reset_index(drop=True),target,f=lab[keep],targeting_scheme='fold',outcome_learner=DummyRegressor(),n_folds=5-j,**opts)
  b.cv_targeting.to_frame(); str(b.cv_targeting.summary());str(b.summary())
  print(j,list(b.cv_targeting.fold_evaluated),[(k,round(e.psi,8),round(e.variance*(keep.sum()-1)/keep.sum(),8),e.inference) for k,e in b.estimates.items()])
  if not j:print([str(l.message)[:115] for l in logs if 'omitted from' in str(l.message)],[(k,f.folds[0].n_iter,f.folds[0].epsilon) for k,f in b.fluctuations.items()])
for cv in [False,True]:
 try:
  b=fit(d.assign(id=np.arange(n)//2),None,cols={'id':'id'},msm=model,cv_evaluation=cv,targeting_scheme='fold')
  w=np.ones(n);ix=next(iter(b.nuisance.folds))[1];w[ix]=0
  for h in [0,1e-10]:
   w[ix]=h
   es,_=b.estimator.retarget(b.data.with_weights(w,estimated=False),b.nuisance,estimands=b.config.estimands)
   print(cv,h,[(v.psi,v.variance,v.inference) for v in es.values()])
 except Exception as ex:print(type(ex).__name__,str(ex)[:100])
