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
for kind in ESTIMATORS:
 for v,b in [(5,1),(2,3)]:
  r=_fit(kind,n_folds=v,repeats=b)
  print(kind.__name__,v,b)
  run('own',lambda:replay(r,tuple(i.folds for i in r.repeats)))
  if b==1:
   for k in (2,3,4):
    split=random_partition(240,k,seed=1)
    run(k,lambda:replay(r,(split,)))
   run('private',lambda:replay(r,_FitSplits((split,))))
  if kind==TMLE:
   run('draw',lambda:num(r.estimator.retarget(r.data,r.nuisance,estimands=['ate'])[0]['ate']))
   print('combined',first(r))
   if b>1:
    print('draw fields',vars(r.repeats[0]).keys())
    path=Path(__file__).with_name('fit.bin')
    r.save(path)
    r=load(path)
    e=copy.copy(r.estimator)
    e.repeats=1
    run('copy',lambda:first(e.refit(r.data)))
    run('copy retarget',lambda:num(e.retarget(r.data,r.nuisance,estimands=['ate'])[0]['ate']))
    run('wrong count',lambda:_estimator(TMLE,n_folds=5).retarget(r.data,r.nuisance,estimands=['ate']))
d=_design_fit(TMLE,5).single()
run('BRR',lambda:replay(d,(d.nuisance.folds,)))
run('drift',lambda:d.diagnostics.learners(checks=('drift',))['drift'].reading)
frame=_frame().assign(cluster=np.arange(240)%20)
for opts in [dict(cluster_variance='jackknife'),dict(n_bootstrap=4)]:
 run(opts,lambda:first(_estimator(TMLE,n_folds=5,**opts).fit(frame,**_columns(TMLE,id='cluster')).single()))
