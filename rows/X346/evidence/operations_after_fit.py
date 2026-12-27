import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import *; from sklearn.ensemble import *
from cleverly import *
from cleverly.interventions import *
from cleverly.sensitivity import ConfounderStrengthGrid, simulated_confounding
from cleverly.datasets import make_shift_dose, make_linear_ate
G=ConfounderStrengthGrid(treatment=(0.,.2),outcome=(0.,.2))
def go(tag,f):
    try: print(f"{tag:55s}", f())
    except Exception as e: print(f"{tag:55s}", type(e).__name__, str(e)[:170])
fr,_=make_shift_dose(n=240,seed=7); fr["Y"]=(fr.Y>fr.Y.median()).astype(float)
def tuned(cap):
    s=CausalStudy(fr,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W1","W2","W3"),treatment_kind="continuous"))
    p=Shift(.5,cap=cap,target="fold_average",name="tuned")
    r=s.identify(ModifiedTreatmentPolicy(p) if False else ModifiedTreatmentPolicy([p])).estimate(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_folds=3,random_state=0,simultaneous=False)
    k=next(k for k in r.estimates if "tuned" in k)
    return [round(c.estimate,5) for c in simulated_confounding(r,estimand=k,grid=G,random_state=3).cells]
go("tuned quantile cap",lambda:tuned(DoseQuantile(.6)))
go("SupportBoundary(GBM)",lambda:tuned(SupportBoundary(GradientBoostingRegressor(loss="quantile",alpha=.9,n_estimators=10,random_state=0),.9,features=("W1","W2"))))
sys.path.insert(0,sys.argv[1]); from tests.unit import _learned_rule_support as S
def rule(est):
    s=CausalStudy(S.law_frame(n=403),design=PointTreatment(outcome="Y",treatment="A",adjustment=S.COVARIATES))
    r=s.identify(est).estimate(outcome_learner=S.outcome_learner(),treatment_learner=S.treatment_learner(),n_folds=5,cv_evaluation=True,simultaneous=False,random_state=0)
    k=next(iter(r.estimates))
    return [round(c.estimate,5) for c in simulated_confounding(r,estimand=k,grid=G,random_state=3).cells]
import inspect; print(inspect.signature(LearnedRuleValue)); print(inspect.signature(LearnedRule))
go("learned rule, plug-in",lambda:rule(LearnedRuleValue()))
for loss in ("dr","blip","weighted","ep"):
    for l in (None,LogisticRegression(),RandomForestRegressor(10,random_state=0,min_samples_leaf=20)):
        go(f"learned rule loss={loss} {type(l).__name__}",lambda:rule(LearnedRuleValue(LearnedRule(loss=loss,learner=l))))
