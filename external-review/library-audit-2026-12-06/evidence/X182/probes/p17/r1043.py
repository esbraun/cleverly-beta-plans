import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import DoseQuantile, Shift
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from cleverly.datasets import make_longitudinal
fr,_ = make_longitudinal(n=300, seed=0)
reg = DynamicRegimen("tuned", (Shift(1.0, cap=DoseQuantile(0.5), target="population"), Shift(1.0, cap=DoseQuantile(0.5), target="population")))
l = LTMLE(regimens={"tuned": reg}, outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), pseudo_learner=LinearRegression(), q_bounds=(0,1), n_folds=2, random_state=0, density_bins=10)
check("1043 LTMLE tuned Shift cap at a categorical node", lambda: l.fit(fr, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"]), "CapabilityError","invalid_declaration",None)
