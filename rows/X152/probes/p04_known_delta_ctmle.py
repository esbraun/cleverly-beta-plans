"""Known mechanism beside a real missing treatment, and beside collaborative_tmle."""
import warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500)
df = draw(1200, 5); df["p0"] = 1-df["p1"]
rng = np.random.default_rng(0); df["DA"] = rng.binomial(1, 0.85, len(df))
for tag, d in (("all-ones DA", df.assign(DA=1)), ("15% missing DA", df)):
    try:
        r = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, treatment_probabilities={0:"p0",1:"p1"}, treatment_missingness="DA")).identify(ATE()).estimate(outcome_learner=LR, treatment_learner=Tripwire(), cross_fit=False, random_state=1)
        print("RAN", tag, r.to_frame()[["psi","support"]].to_dict("records"), r.config.treatment_mechanism)
    except Exception as e: print("RAISE", tag, type(e).__name__, str(e)[:250])
for m in ("collaborative_tmle",):
    try:
        r = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, treatment_probabilities={0:"p0",1:"p1"})).identify(ATE()).estimate(method=m, outcome_learner=LR, treatment_learner=Tripwire(), random_state=1)
        print("RAN", m, r.to_frame()[["psi","support"]].to_dict("records"))
    except Exception as e: print("RAISE", m, type(e).__name__, str(e)[:250])
