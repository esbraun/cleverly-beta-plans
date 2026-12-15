import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from dataclasses import replace
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.datasets import make_linear_ate
from cleverly.sensitivity import omitted_variable_bounds, sensitivity_elements
from tests.conftest import ConstantProbability

frame,_ = make_linear_ate(n=400, seed=94)
fit = TMLE(outcome_learner=LinearRegression(), treatment_learner=ConstantProbability(0.01), g_bounds=(0.001,0.999), cross_fit=False, estimands=("ate",), simultaneous=False, random_state=0).fit(frame, outcome="Y", treatment="A").single()
check("198 nu2 DR not positive: sensitivity_elements", lambda: sensitivity_elements(fit,"ate"), "CapabilityError","invalid_declaration","nu\\^2")
check("198 nu2 DR not positive: result.sensitivity.omitted_confounding", lambda: fit.sensitivity.omitted_confounding("ate"), "CapabilityError","invalid_declaration","nu\\^2")

sc = fit.sensitivity
print([a for a in dir(sc) if not a.startswith('_')])
for c in sc.capabilities:
    if "omitted" in c.operation or "elements" in c.operation or "robust" in c.operation:
        print("  cap", c.operation, c.available, getattr(c,'refusal',None) and c.refusal.reason)
