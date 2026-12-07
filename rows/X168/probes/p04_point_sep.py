"""X168 probe 04: compare point TMLE's positivity warning with TimeToEvent at A = W1."""
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy
from cleverly.datasets import make_point_survival
base, _ = make_point_survival(n=1500, seed=1, n_times=4)
g = base.copy(); g["A"] = g["W1"]; g["Y"] = ((g.event == 1) & (g.time <= 4)).astype(int)
from cleverly import PointTreatment, ATE
LR = LogisticRegression(max_iter=1000)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    r = CausalStudy(g, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).estimate(ATE(), outcome_learner=LR, treatment_learner=LR, cross_fit=False)
print(r)
for x in w: print("W:", x.category.__name__, str(x.message)[:300])
