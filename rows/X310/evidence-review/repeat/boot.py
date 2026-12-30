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
def check(kind,v,b):
 frame=_frame().assign(j=np.arange(240)%20)
 for opts in [dict(cluster_variance='jackknife'),dict(n_bootstrap=4)]:
  try:
   q=_estimator(kind,n_folds=v,repeats=b,**opts).fit(frame,**_columns(kind,id="j"))
   if kind==TMLE:q=q.single()
   e=next(iter(q.estimates.values()))
   print(kind.__name__,v,opts,e.ci,e.support.label)
  except Exception as e:print(kind.__name__,v,opts,type(e).__name__,str(e)[:165])
for kind in ESTIMATORS[:2]:
 for v,b in [(5,1),(2,3)]:check(kind,v,b)
d=_design_fit(TMLE,5).single()
run('BRR re-draw',lambda:first(d.estimator.refit(d.data)))
run('BRR freeze',lambda:replay(d,(d.nuisance.folds,)))
r=_fit(TMLE,n_folds=5)
f=r.nuisance.folds
from cleverly.learners.crossfit import Folds
labels=np.array(f.assignment)
labels[labels==4]=0
q=Folds(labels,4)
run('4 plain',lambda:replay(r,(q,)))
run('4 list',lambda:replay(r,[q]))
run('4 private',lambda:replay(r,_FitSplits([q])))

