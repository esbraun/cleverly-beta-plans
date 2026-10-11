import numpy as np, warnings
import cleverly
assert "beta-x25" in cleverly.__file__
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LinearRegression, LogisticRegression
frame, truth = make_longitudinal(n=600, seed=1, cluster_size=15, backend="pandas")
est = LTMLE({"always": 1, "never": 0}, reference="never", outcome_learner=LogisticRegression(max_iter=1000),
    pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
    censoring_learner=LogisticRegression(max_iter=1000), n_folds=5, learner_folds=2, simultaneous=False, random_state=7)
res = est.fit(frame, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"], id="id")
print(res.folds.origin, res.inference_status)
print(res.summary())
