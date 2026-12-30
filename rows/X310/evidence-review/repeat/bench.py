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
from tests.unit.test_learned_rule_fold_covariance_readers import fit, effect_frame, NAME, LearnedRule, Modifiers, benchmark
mods=Modifiers(["W1"],domains={"W1":(-1.,1.)})
for k,b in [(5,1),(2,3)]:
 def bench():
  r=fit(effect_frame(),learned_rule=LearnedRule(loss="ep", modifiers=mods,fold_covariance=False),n_folds=k,repeats=b)
  return benchmark(r,['W2'],estimand=NAME,random_state=0)
 run('bench',bench)
for kind in ESTIMATORS:
 r=_fit(kind,n_folds=2,repeats=3)
 run(kind.__name__,lambda:first(r.repeats[0]))
r=_fit(TMLE,n_folds=5,repeats=3)
run('T05',lambda:first(r.repeats[0]))

