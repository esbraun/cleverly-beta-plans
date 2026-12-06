"""Detail of two planned_fits rows from p08: riesz MTP (fits > candidate fits) and adaptive_iptw (upper vs counted)."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import _count
from sklearn.linear_model import LogisticRegression
import cleverly as cv
from cleverly import CausalStudy, PointTreatment
from cleverly.interventions import Shift
rng = np.random.default_rng(0); n = 400
W = rng.normal(size=(n, 3)); dose = W[:,0] + rng.normal(size=n)
df = pd.DataFrame(W, columns=["W1","W2","W3"]).assign(A=(rng.random(n) < 0.5).astype(float), M=(rng.random(n)<0.5).astype(float), dose=dose)
eff = CausalStudy(df, design=PointTreatment(outcome="M", treatment="dose", adjustment=("W1","W2","W3"), treatment_kind="continuous")).identify(cv.ModifiedTreatmentPolicy([Shift(0.5, cap=None)]))
p = eff.planned_fits("riesz_tmle", outcome_learner=LogisticRegression(), random_state=1)
print(p.summary(detail="full"))
print(p.to_frame())
eff2 = CausalStudy(df, design=PointTreatment(outcome="M", treatment="A", adjustment=("W1","W2","W3"))).identify(cv.ATE())
p2 = eff2.planned_fits("adaptive_iptw", outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=1)
print(p2.summary(detail="full")); print("min_fits", p2.min_fits, "exact", p2.exact)
