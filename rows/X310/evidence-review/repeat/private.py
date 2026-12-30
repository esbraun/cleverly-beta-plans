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
from tests.unit.test_learned_rule_intermediate import cde_tmle,cde_frame,FIT,NAME
from tests.unit.test_learned_rule_fold_covariance_readers import fit,effect_frame,LearnedRule,Modifiers
from tests.unit.test_simulated_confounding_learned_rule import _fit as learned,_GRID,support
from cleverly.validation import refute,planned_refits
from cleverly.sensitivity import simulated_confounding,benchmark
from cleverly.learners import GLM
def replay2(r):
 return r.estimator.refit(r.data,frozen_folds=_FitSplits((random_partition(r.data.n,2,seed=1),)),intermediate_value=r.intermediate_value)
def saved():
 e=TMLE(n_folds=5,estimands=('ate','ey'),simultaneous=True,random_state=0,treatment_learner=GLM(),outcome_learner=GLM())
 r=e.fit(_frame(),**_columns(TMLE)).single()
 q=replay2(r)
 p=Path(__file__).with_name("marked.bin")
 q.save(p)
 q=load(p)
 print('band',q.simultaneous.support.label,first(q),q.estimator._exempt_fold_floor)
 run('loaded ordinary',lambda:replay(q,(q.nuisance.folds,)))
 run('loaded default',lambda:first(q.estimator.refit(q.data)))
 run('marked drift',lambda:q.diagnostics.learners(checks=('drift',),random_state=0)['drift'].reading)
def place():
 r=replay2(cde_tmle().fit(cde_frame(),**FIT)[0.])
 args=dict(tests=('placebo',),estimand=NAME,n_replicates=3,random_state=0)
 run('preview',lambda:planned_refits(r,**args))
 t=refute(r,**args).tests[0]
 return t.statistic_pvalue,t.passed,t.detail
def bench():
 m=Modifiers(["W1"],domains={"W1":(-1.,1.)})
 r=replay2(fit(effect_frame(),learned_rule=LearnedRule(loss='ep',modifiers=m,fold_covariance=False)))
 return benchmark(r,['W2'],estimand=NAME,random_state=0)
def sim():
 r=replay2(learned())
 x=simulated_confounding(r,support.NAME,grid=_GRID,random_state=3)
 return x.complete,x.cells[-1]
for f in [saved,place,bench,sim]:run(f.__name__,f)

