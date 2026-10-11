import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from tests.unit.test_composite_missing_data import _gaussian_frame
f = _gaussian_frame(2)
L = dict(outcome_learner=LogisticRegression(max_iter=2000), treatment_learner=LogisticRegression(max_iter=2000),
         missingness_learner=LogisticRegression(max_iter=2000), cross_fit=False, simultaneous=False)
g = f.assign(A=np.where(f["DeltaA"]==1, f["A"], 0.0), Y=np.nan_to_num(f["Y"]))
r = TMLE(estimands="all", **L).fit(g, outcome="Y", treatment="A", covariates=["W"]).single()
print("complete all", list(r.estimates))
r = TMLE(estimands="all", **L).fit(g, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single()
print("delta all", list(r.estimates))
f["S"] = (f["W"] > 0).astype(int)
r = TMLE(estimands=("ate",), **L).fit(f, outcome="Y", treatment="A", covariates=["W","S"], delta="Delta", treatment_delta="DeltaA", strata=["S"]).single()
print("strata", list(r.estimates), r.extra["missing_data"])
