"""Run in both worktrees to identify pre-existing refusals and status precedence."""
from routing2 import fitcase, M, DRTMLE, np, CausalData, warnings
from cleverly.sensitivity import truncation_curve
from cleverly.estimators.serialize import dumps,loads
from cleverly.estimators import TMLE
from screen import reduced
from sklearn.linear_model import LogisticRegression
from cleverly.validation import score_check
warnings.simplefilter("ignore")
def show(label,call):
 try:
    value=call()
 except Exception as error:
    print(label,type(error).__name__,str(error)[:350])
 else: print(label,value)
for kind in ('missing','composite'):
 a=fitcase(kind)
 def replay(conditions):
    e=a.estimator.retarget(a.data,a.nuisance,estimands=('ate',),conditions=conditions)[0]['ate']
    return (a.estimates['ate'].support.label,e.support.label,e.psi)
 show(kind,lambda:replay(()))
 show(kind+' with conditions',lambda:replay(a.config.support_conditions))
r=fitcase("foldwise")
r.estimator.guard=('Q',)
show("changed guard sweep",lambda:truncation_curve(r,[.05]))
show("other estimator",lambda:TMLE(n_folds=5).retarget(r.data,r.nuisance,estimands=('ate',)))
for name in ('zero','strata','one','allone','zeroarm','cap','estimated_g_cap','bi','bi_unused','step','twofold','base','units','multi','companion','sample','estimated_w'):
 def check():
    a=fitcase(name)
    e=next(iter(a.estimates.values()))
    return (a.extra['drtmle'].guard_in_force,e.psi,e.inference,e.support.label,a.solved_corrections,len(score_check(a).rows))
 show(name,check)
