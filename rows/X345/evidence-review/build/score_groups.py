# X345 review: labels of a joint group. Passes on 9318aa3d; the mutants named in the review survive the module.
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from dataclasses import replace
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import TMLE,DRTMLE
from cleverly.interventions import Static
from cleverly._support import score_reason
from cleverly.estimators.tmle import _score_equations
from cleverly.validation.score import score_check
from tests.unit.test_constant_arm_any_outcome import frame,settings,point
def reason(fit,group):
    rep=fit.repeats[0]; f=rep.fluctuations[group]
    alt=replace(fit,repeats=(replace(rep,fluctuations={**rep.fluctuations,group:replace(f,score=np.ones_like(f.score))}),))
    return score_reason(_score_equations(alt,score_check(alt)))
d=frame(5.)
fit=TMLE(**settings(),interventions=[Static(1),Static(0)]).fit(d,outcome="Y",treatment="A",covariates=["W","V"]).single()
assert "joint" in reason(fit,"regime")           # a shown member keeps the row  (mutant: any for all)
assert reason(point(d,("att","ey1")),"att") is None   # every member withheld       (mutant: never drop)
dr=DRTMLE(estimands=("ey0","ey1"),cross_fit=False,reduced_outcome_learner=LinearRegression(),reduced_treatment_learner=LogisticRegression(),reduced_mechanism_residual_learner=LinearRegression(),**settings()).fit(d,outcome="Y",treatment="A",covariates=["W","V"]).single()
ch=score_check(dr); rows=[replace(r,score=1e6,passed=False) if r.kind=="correction" else r for r in ch.rows]
kept=[r.name for r in _score_equations(dr,replace(ch,rows=tuple(rows))).rows if r.kind=="correction"]
print("all corrections",[r.name for r in ch.rows if r.kind=="correction"]); print("kept",kept)
x=frame(5.); m=(x.A==0)&(x.M==0); x.loc[m,"Y"]=np.arange(m.sum())%2
cde=TMLE(estimands=("ey0","ey1"),**settings()).fit(x,outcome="Y",treatment="A",covariates=["W","V"],intermediate="M")[1.]
print("cde",(reason(cde,"mean") or "")[:140])
