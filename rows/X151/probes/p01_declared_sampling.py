"""T1 extra focus: declared sampling is never replaced by a learned one (exact).
Two-phase with sampling_probability=: changing sampling_learner must not move any number.
Case-control with prevalence=: no sampling learner is consulted at all."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.dummy import DummyClassifier
from cleverly import ATE, CausalStudy, PointTreatment, CaseControl
from cleverly.datasets import make_binary_outcome

class Boom(DummyClassifier):
    def fit(self, X, y, sample_weight=None):
        raise RuntimeError("sampling learner was fitted")

cohort, _ = make_binary_outcome(n=2000, seed=3)
rng = np.random.default_rng(3)
cohort["pi"] = np.where(cohort["Y"] == 1, 0.8, 0.3)
cohort["C"] = (rng.random(len(cohort)) < cohort["pi"]).astype(float)
cohort.loc[cohort["C"] == 0.0, ["A", "W3"]] = np.nan
LR = lambda: LogisticRegression(max_iter=1000)
for cf in (False, True):
    out = {}
    for name, sl in (("logistic", LR()), ("dummy", DummyClassifier(strategy="prior")), ("boom", Boom())):
        st = CausalStudy(cohort, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"),
                         phase_two="C", phase_one=("W1", "W2", "Y"), sampling_probability="pi"))
        try:
            r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), sampling_learner=sl, phase_one_learner=LinearRegression(), cross_fit=cf, random_state=0)
            e = r["ate"]; out[name] = (e.psi, e.std_error, e.support.label)
        except Exception as ex:
            out[name] = f"{type(ex).__name__}: {str(ex)[:150]}"
    print("two-phase declared pi, cross_fit", cf, out)

population, _ = make_binary_outcome(n=4000, seed=6)
prev = float(population["Y"].mean())
cc = pd.concat([population[population.Y == 1].sample(frac=0.3, random_state=6), population[population.Y == 0].sample(frac=0.6, random_state=6)], ignore_index=True)
for cf in (False, True):
    out = {}
    for name, sl in (("logistic", LR()), ("boom", Boom())):
        st = CausalStudy(cc, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), case_control=CaseControl(prevalence=prev)))
        try:
            r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), sampling_learner=sl, cross_fit=cf, random_state=0)
            e = r["ate"]; out[name] = (e.psi, e.std_error, e.support.label)
        except Exception as ex:
            out[name] = f"{type(ex).__name__}: {str(ex)[:150]}"
    print("case-control, cross_fit", cf, out)
