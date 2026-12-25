from proto import *
from cleverly.interventions.learned import freeze_learned_rule
def tr(f):
    try: return f()
    except Exception as e: return type(e).__name__+": "+str(e)[:230]
d,g=law(600,2); res=fit(d,g,seed=1); k=list(res.estimates)[0]
z=freeze_learned_rule(res); zf=freeze_learned_rule(res,fold_rules=True)
print("default freeze folds",z.folds,"fold_rules",z.fold_rules)
def go(rule,**kw):
    r=fit(d,g,rule=rule,**kw); e=r.estimates[k]; return "%.6f se %.6f %s"%(e.psi,e.std_error,e.support.label)
print("fit",res[k].psi,res[k].std_error)
for s in (1,2): print("default seed",s,tr(lambda:go(z,seed=s))); print("fold_rules seed",s,tr(lambda:go(zf,seed=s)))
print("other outcome learner, same folds",tr(lambda:go(z,seed=1,outcome_learner=LogisticRegression(C=.01))))
print("repeats",tr(lambda:go(z,seed=1,repeats=3)))
r3=fit(d,g,seed=1,repeats=3); print("freeze repeats",tr(lambda:freeze_learned_rule(r3))); z3=freeze_learned_rule(r3,fold_rules=True); print(tr(lambda:go(z3,seed=1,repeats=3)), r3[k].std_error); print("subset of splits",tr(lambda:go(z3,seed=1,repeats=1)))
# estimates of two fits with other folds of the same sizes: does anything refuse today?
from cleverly.inference.results import estimate_covariance
from cleverly.inference.results import smooth_contrast
o=fit(d,g,seed=2); m={"a":res[k],"b":o[k]}
res=res
print("covariance across fits",tr(lambda:estimate_covariance(m,["a","b"])))
print("contrast across fits",tr(lambda:smooth_contrast(m,lambda x:x[0]-x[1],["a","b"],n=600).variance))
# levels
d["Z"]=np.random.default_rng(3).binomial(1,.5,600)*1.
e=TMLE(learned_rule=LearnedRule(),outcome_learner=lr(),treatment_learner=lr(),intermediate_learner=lr(),n_folds=5,random_state=1)
rs=tr(lambda:e.fit(d,outcome="Y",treatment="A",covariates=["W1","W2"],intermediate="Z")); print(type(rs),rs if isinstance(rs,str) else "")
if not isinstance(rs,str):
    L=list(rs); print(L); fz=freeze_learned_rule(rs[L[0]]); 
    print("levels share folds",np.array_equal(rs[L[0]].repeats[0].nuisance.folds.assignment,rs[L[1]].repeats[0].nuisance.folds.assignment), "frozen level",fz.intermediate_level)
rr=fit(d,g,rule=z,seed=1,repeats=3); a0=np.asarray(res.repeats[0].nuisance.folds.assignment)
print("replay of a one-split freeze with repeats=3: split folds equal the fit's",[bool(np.array_equal(a0,np.asarray(q.nuisance.folds.assignment))) for q in rr.repeats])
