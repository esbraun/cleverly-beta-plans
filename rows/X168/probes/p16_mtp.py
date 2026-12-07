"""X168 probe 16: modified treatment policy on a baseline dose (hazard and iterated mean) against the
dataset's exact truth; shift past the support."""
import warnings, inspect
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeMean, TimeToEvent
from cleverly.interventions import Shift
from cleverly.datasets import make_point_survival
from cleverly.datasets.survival_point import point_survival_truth
warnings.simplefilter("ignore")
print(inspect.signature(point_survival_truth))
LR = LogisticRegression(max_iter=1000)
IM = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR)
HZ = dict(outcome_learner=LR, treatment_learner=LR, censoring_learner=LR, survival_model="hazard", targeting="one_step")
dose, _ = make_point_survival(n=4000, seed=2, n_times=4, dose="discrete")
print(dose.D.describe())
D = TimeToEvent(time="time", event="event", treatment="D", baseline=("W1", "W2"), grid=(1, 2, 3, 4), continuous_treatment=False)
for model, kw in (("im", IM), ("hazard", HZ)):
    for pol in (Shift(0.5, cap=2.0), Shift(5.0, cap=None)):
        try:
            r = CausalStudy(dose, design=D).estimate(RegimeMean({"shift": pol}, horizons=(4,)), cross_fit=False, **kw)
            e = r["risk_regimen[shift @ t=4]"]; print(model, pol, round(e.psi, 4), e.ci, e.support.label)
        except Exception as exc:
            print(model, pol, type(exc).__name__, str(exc)[:250])

# exact: saturated outcome models make the targeting step a no-op, so the MTP estimate is the
# plug-in g-formula: the mean over units of the stratum Kaplan-Meier risk at (W1, W2, min(D + 1, 5)).
from _cells import CellMean, CellClf
def km_risk(frame, w1, w2, d, grid=(1, 2, 3, 4)):
    sub = frame[(frame.W1 == w1) & (frame.W2 == w2) & (frame.D == d)]; S = 1.0
    for g in grid:
        risk = sub[sub.time >= g]; n = len(risk); dd = ((risk.time == g) & (risk.event == 1)).sum()
        S *= 1 - (dd / n if n else 0)
    return 1 - S
hand = np.mean([km_risk(dose, a, b, min(c + 1, 5)) for a, b, c in dose[["W1", "W2", "D"]].itertuples(index=False)])
for model, kw in (("im", dict(outcome_learner=CellMean(), pseudo_learner=CellMean())), ("hazard", dict(outcome_learner=CellClf(), survival_model="hazard", targeting="one_step"))):
    r = CausalStudy(dose, design=D).estimate(RegimeMean({"shift": Shift(1.0, cap=5.0)}, horizons=(4,)), cross_fit=False, treatment_learner=LR, censoring_learner=CellClf(), **kw)
    print("exact MTP", model, r["risk_regimen[shift @ t=4]"].psi, "hand", hand)
