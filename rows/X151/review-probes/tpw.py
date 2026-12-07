import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
f, _ = make_binary_outcome(n=1200, seed=3); rng = np.random.default_rng(3)
f["pi"] = np.where(f.Y == 1, 0.8, 0.3); f["C"] = (rng.random(1200) < f.pi).astype(float); f.loc[f.C == 0, ["W3"]] = np.nan
f["w"] = rng.integers(1, 3, 1200).astype(float)
dup = f.loc[f.index.repeat(f.w.astype(int))].reset_index(drop=True)
def fit(fr, **d):
    st = CausalStudy(fr, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"), phase_two="C", phase_one=("W1","W2","Y","A"), sampling_probability="pi", **d))
    r = st.estimate(ATE(), outcome_learner=LR(C=1e6, max_iter=2000), treatment_learner=LR(C=1e6, max_iter=2000), phase_one_learner=__import__("sklearn.linear_model").linear_model.LinearRegression(), cross_fit=False, random_state=0)
    return r["ate"].psi, r["ate"].std_error, r["ate"].support.label, r["ate"].support.row
print("weights", fit(f, weights="w")); print("dup    ", fit(dup)); f2 = f.copy(); f2["w"] = f2.w * 7.3; print("scaled ", fit(f2, weights="w"))
