from proto import *
from functools import partial
from collections import Counter
from cleverly.interventions._rule_learners import fit_fold_rule
from cleverly.effect_modification import Modifiers
# an EP fit that runs today, and the same rule learned without a pair of folds
M=Modifiers(["W1","W3"],domains={"W1":(-1.,1.)},levels={"W3":(0.,1.)})
for V,k in ((3,15),(5,15),(5,25),(10,15),(10,25)):
  c=Counter(); msg=None
  for s in range(8 if V==10 else 12):
    r=np.random.default_rng([4,s]); d,g=law(800,s); d["W3"]=0.; d.loc[r.choice(800,k,False),"W3"]=1.
    e=TMLE(learned_rule=LearnedRule(loss="ep",modifiers=M),outcome_learner=lr(),treatment_learner=lr(),n_folds=V,random_state=s)
    try: res=e.fit(d,outcome="Y",treatment="A",covariates=["W1","W2","W3"],treatment_probabilities=np.column_stack([1-g,g])).single()
    except Exception as q: c["fit refuses today"]+=1; continue
    nu=res.repeats[0].nuisance; at=np.asarray(nu.folds.assignment); bad=0; tot=0; est=res.estimator
    for u in range(V):
      for v in range(u+1,V):
        tot+=1
        try: fit_fold_rule(res.data,np.flatnonzero((at!=u)&(at!=v)),loss="ep",learner=None,fit_inner=partial(est._inner_rule_nuisances,scaler=nu.scaler),scaler=nu.scaler,g_bounds=(.03,.97),seed=1,modifiers=M,alpha=est.alpha)
        except Exception as q: bad+=1; msg=type(q).__name__+": "+str(q)[:260]
    c["runs today, a pair raises" if bad else "runs today, all pairs fit"]+=1
  print("folds",V,"rows in the rare level",k,"of 800",dict(c)); 
  if msg: print("   ",msg)
