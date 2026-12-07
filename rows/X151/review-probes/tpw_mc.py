import warnings, sys; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
from sklearn.pipeline import make_pipeline; from sklearn.preprocessing import PolynomialFeatures
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
z = []
for s in range(int(sys.argv[1])):
    f, truth = make_binary_outcome(n=3000, seed=900 + s); rng = np.random.default_rng(s)
    f["pi"] = np.where(f.Y == 1, 0.8, 0.3); f["C"] = (rng.random(3000) < f.pi).astype(float); f.loc[f.C == 0, ["W3"]] = np.nan
    f["w"] = rng.lognormal(0, 0.8, 3000)
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"), phase_two="C", phase_one=("W1","W2","Y","A"), sampling_probability="pi", weights="w"))
    e = st.estimate(ATE(), outcome_learner=LR(C=1e6, max_iter=2000), treatment_learner=LR(C=1e6, max_iter=2000), phase_one_learner=make_pipeline(PolynomialFeatures(2), LinearRegression()), cross_fit=False, random_state=0)["ate"]
    z.append((e.psi - truth["ate"]) / e.std_error)
z = np.array(z); print("R", len(z), "coverage", np.mean(np.abs(z) < 1.96), "mean z", z.mean(), "sd z", z.std(ddof=1))
