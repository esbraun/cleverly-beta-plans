"""The estimate a study gives after a learner that writes to its input. Run with PYTHONPATH=<tree>/src."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
warnings.simplefilter("ignore")
N = 200
r = np.random.default_rng(1)
W1, W2 = r.normal(size=(2, N)); A = (r.random(N) < .5).astype(float)
frame = pd.DataFrame(dict(Y=A + W1 + r.normal(size=N), A=A, W1=W1, W2=W2))
class T(LogisticRegression):
    def predict_proba(self, X): X -= 1; return super().predict_proba(X)
s = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
def ate(learner):
    k = dict(outcome_learner=LinearRegression(), treatment_learner=learner, cross_fit=False, random_state=0)
    return s.identify(ATE()).estimate(**k).estimates["ate"].psi
print("before", ate(LogisticRegression())); ate(T()); ate(T()); print("after two fits with the writing learner", ate(LogisticRegression()))
