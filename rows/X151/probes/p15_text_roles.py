"""X151-F7: sampling_probability= and a 0/1 outcome stored as text are cast to float silently."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
f, _ = make_binary_outcome(n=1000, seed=3); rng = np.random.default_rng(3)
f["pi"] = np.where(f.Y == 1, 0.8, 0.3); f["C"] = (rng.random(1000) < f.pi).astype(float); f.loc[f.C == 0, ["W3"]] = np.nan
K = dict(outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0)
D = dict(treatment="A", adjustment=("W1", "W2", "W3"), phase_two="C", phase_one=("W1", "W2", "Y", "A"), sampling_probability="pi")
a = CausalStudy(f, design=PointTreatment(outcome="Y", **D)).estimate(ATE(), phase_one_learner=LinearRegression(), **K)["ate"]
b = CausalStudy(f.assign(pi=f.pi.astype(str)), design=PointTreatment(outcome="Y", **D)).estimate(ATE(), phase_one_learner=LinearRegression(), **K)["ate"]
print("pi numeric", a.psi, "pi as strings", b.psi)
g = f.drop(columns=["pi", "C"]).dropna()
c = CausalStudy(g.assign(Y=g.Y.astype(int).astype(str)), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"))).estimate(ATE(), **K)["ate"]
print("outcome '0'/'1' strings", c.psi, c.support.label)
