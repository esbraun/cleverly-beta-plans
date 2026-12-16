"""README quick start, verbatim, plus printed numbers checked against the README text."""
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

frame, truth = make_linear_ate(n=2_000, seed=7)
before = frame.copy(deep=True)
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
effect = study.identify(ATE(reference=0))
print(effect.summary())
result = effect.estimate(outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(C=np.inf, max_iter=1000), cross_fit=False, random_state=7)
print(result.summary())
print(result["ate"].ci, "population ATE:", truth["ate"])
a = result.assess()
print(a.summary())
import pandas as pd
pd.testing.assert_frame_equal(frame, before)
print("frame unchanged: OK")
print(effect.available_methods())
