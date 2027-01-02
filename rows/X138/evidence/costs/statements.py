"""Plan only. Deterministic synthetic dimensions, no study data."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
from cleverly.learners import _cost
from cleverly._cost_check import best_wall_hours

def design(n,p):
    i=np.arange(n)
    cols={f"x{j}":np.sin((j+1)*i*.031) for j in range(p)}
    f=pd.DataFrame(cols)
    f["y"]=i%3==1
    f["y"]=f.y.astype(int)
    for t in range(5):
        f[f"a{t}"]=(i//(t+1))%2
    return f,list(cols)

def show(name,engine,plan):
    print(name,plan.priced_fits,plan.unpriced_fits,plan.default_core_hours)
    print(plan.summary())
    if plan.default_core_hours:
        print("Warning rendering (independent of trigger)",_cost.warning_text(plan,1,best_wall_hours(plan,engine,1,end="low")))
    print(flush=True)

f,x=design(20000,30)
opts=dict(outcome="y",treatment="a0",covariates=x)
for name,settings in [("ATE",{}),("mixed",dict(treatment_learner=LogisticRegression())),
                      ("own",dict(treatment_learner=LogisticRegression(),outcome_learner=LogisticRegression())),
                      ("four threads",dict(threads_per_fit=4)),("splits",dict(repeats=2))]:
    engine=TMLE(estimands=("ate",),random_state=85035173,**settings)
    show(name,engine,engine._planned_fits(f,**opts))
f["s"]=np.arange(len(f))%5
f["wt"]=1+np.arange(len(f))%3
engine=TMLE(random_state=85035173)
show("weighted strata",engine,engine._planned_fits(f,**{**opts,"covariates":x+["s"]},weights="wt",strata=["s"]))
f,x=design(100000,100)
engine=LTMLE({"always":1,"never":0},reference="never",random_state=85035173)
show("X163-F10 dimensions",engine,engine._planned_fits(f,outcome="y",treatment=[f"a{t}" for t in range(5)],baseline=x,time_varying=[[] for _ in range(5)]))
from unittest.mock import patch
from cleverly.validation import _learner_cost
from tests.unit.test_learner_check_cost import _fit
result=_fit()
f,x=design(2000,30)
engine=TMLE(random_state=85035173)
for k in (2,1,0):
    costs={key:v for key,v in _cost.COSTS.items() if key[1]=="classification"}
    with patch.dict(_cost.COSTS,dict(list(costs.items())[:k]),clear=True):
        plan=engine._planned_fits(f,**opts)
        show(f"{k} classification pairs",engine,plan)
        print(_learner_cost.statement(result,plan)[0])
