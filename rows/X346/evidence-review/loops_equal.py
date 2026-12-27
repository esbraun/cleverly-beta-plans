"""Digest of whole refutation reports and simulated-confounding cells; the same line is expected before and after the change."""
import hashlib, warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from cleverly import ATE, CausalStudy, LongitudinalTreatment, PointTreatment, RegimeContrast
from cleverly.datasets import make_linear_ate, make_longitudinal
from cleverly.sensitivity import ConfounderStrengthGrid, simulated_confounding
from cleverly.validation import refute
f, _ = make_linear_ate(n=400, seed=3)
def digest(x): return hashlib.sha256(repr(x).encode()).hexdigest()[:16]
for name, o, t in (("linear", Ridge(), LogisticRegression()), ("forest, live RandomState", RandomForestRegressor(10, random_state=np.random.RandomState(4)), RandomForestClassifier(10, min_samples_leaf=20, random_state=2))):
    for cf in (False, True):
        r = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))).identify(ATE()).estimate(outcome_learner=o, treatment_learner=t, cross_fit=cf, q_bounds=(-40.0, 40.0), random_state=0, simultaneous=False)
        out = refute(r, estimand="ate", tests=("placebo", "random_common_cause", "subset"), n_replicates=8, random_state=1)
        print(name, cf, digest(out.to_frame().to_csv(float_format="%a") if hasattr(out, "to_frame") else out.summary()), end=" ")
        if name == "linear": print(digest([float(c.estimate).hex() for c in simulated_confounding(r, estimand="ate", grid=ConfounderStrengthGrid(treatment=(0.0, 0.2), outcome=(0.0, 0.2)), random_state=3).cells]), end=" ")
        print()
L, _ = make_longitudinal(n=400, seed=12)
r = CausalStudy(L, design=LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])).identify(RegimeContrast(regimens={"a1": [1, 1], "a0": [0, 0]}, reference="a0")).estimate(
    outcome_learner=LogisticRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(), random_state=5, n_folds=2, simultaneous=False)
k = [k for k in r.estimates if "ate" in k or "-" in k or "vs" in k] or list(r.estimates)
out = refute(r, estimand=k[-1], tests=("random_common_cause", "subset"), n_replicates=5, random_state=1); print("longitudinal", k[-1], digest(out.summary()))
