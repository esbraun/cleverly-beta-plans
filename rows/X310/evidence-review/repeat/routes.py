import warnings,copy
warnings.filterwarnings("ignore")
from pathlib import Path
from tests.unit.test_few_folds import _fit,_frame,_columns,_estimator,_design_fit,ESTIMATORS,TMLE,random_partition,_FitSplits,np
from cleverly.estimators.serialize import load
def run(name,f):
 try:
  x=f()
  print(name,str(x)[:450])
 except Exception as e: print(name,type(e).__name__,str(e)[:156])
def num(e):
 return tuple(getattr(e,k,None) for k in ('psi','std_error','ci','pvalue')),str(getattr(e,'support',None))[:85]
def first(r): return num(next(iter(r.estimates.values())))
def replay(r,s):
 return first(r.estimator.refit(r.data,frozen_folds=s,frozen_seeds=tuple(range(len(s)))))
from tests.unit.test_learned_rule_intermediate import fit_cde,NAME
from tests.unit.test_simulated_confounding_learned_rule import _fit as learned,_GRID,support
from cleverly.sensitivity import benchmark,simulated_confounding
from cleverly.validation import refute
def show(x):
 print(type(x).__name__,list(vars(x)) if hasattr(x,'__dict__') else list(getattr(x,'__slots__',())))
 return str(x)[:450]
def placebo(v,b):
 q=fit_cde(n_folds=v,repeats=b)[0.]
 return show(refute(q,estimand=NAME,tests=('placebo',),n_replicates=3,random_state=0).tests[0])
for k,b in [(5,1),(2,3)]:
 run('placebo',lambda:placebo(k,b))
 r=_fit(TMLE,n_folds=k,repeats=b)
 run('drift',lambda:r.diagnostics.learners(checks=('drift',),random_state=0)['drift'].reading)
 run('stability',lambda:show(r.diagnostics.refute(tests=('bootstrap_stability',),estimand='ate',n_replicates=3,random_state=0).tests[0]))
r=learned()
run('benchmark',lambda:show(benchmark(r,['W2'],estimand=support.NAME,random_state=0)))
run('sim',lambda:show(simulated_confounding(r,estimand=support.NAME,grid=_GRID,random_state=3).cells[-1]))

