"""X168 probe 14: hazard and isotonic refusals (H codes) refuse with a named CapabilityError or
configuration error before fitting, and planned_fits raises the same refusal."""
import warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeMean, RegimeContrast, TimeToEvent, LongitudinalTreatment, MSMProjection
from cleverly.msm import MSM
from cleverly.interventions import Shift
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
f, _ = make_point_survival(n=600, seed=1, n_times=4)
D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
base = dict(outcome_learner=LR, treatment_learner=LR, censoring_learner=LR, cross_fit=False)
EST = RegimeMean({"arm1": 1, "arm0": 0}, horizons=(4,))
def line(plan, time, cov):
    n = len(cov); return np.column_stack([np.ones(n), np.full(n, float(plan == "arm1")), np.full(n, time)])
msm = MSM(design=line, terms=("i", "a", "t"), design_kind="known")
wide, _ = make_point_survival(n=600, seed=1, n_times=3, time_varying=True, layout="wide")
DW = LongitudinalTreatment(outcome=("Y1", "Y2", "Y3"), treatment="A", baseline=("W1", "W2"), time_varying=((), ("L2",), ("L3",)), censoring=("C1", "C2", "C3"))
dose, _ = make_point_survival(n=600, seed=1, n_times=4, dose="continuous") if True else (None, None)
cases = [
    ("H4 one_step on iterated_mean", f, D, EST, dict(targeting="one_step", pseudo_learner=LinearRegression())),
    ("H5 msm + isotonic", f, D, MSMProjection(msm, regimens={"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), dict(isotonic=True, pseudo_learner=LinearRegression())),
    ("H6 pseudo_learner + hazard", f, D, EST, dict(survival_model="hazard", pseudo_learner=LinearRegression())),
    ("H8 unknown survival_model", f, D, EST, dict(survival_model="weibull")),
    ("H8 unknown targeting", f, D, EST, dict(survival_model="hazard", targeting="newton")),
    ("H8 step_size 0", f, D, EST, dict(survival_model="hazard", targeting="one_step", step_size=0.0)),
    ("H9 q_bounds + hazard", f, D, EST, dict(survival_model="hazard", q_bounds=(0.01, 0.99))),
    ("H13 step_bound + one_step", f, D, EST, dict(survival_model="hazard", targeting="one_step", step_bound=0.1)),
    ("H14 msm + hazard iterative", f, D, MSMProjection(msm, regimens={"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), dict(survival_model="hazard")),
    ("H28 hazard iterative + L", wide, DW, RegimeMean({"arm1": 1, "arm0": 0}, horizons=(3,)), dict(survival_model="hazard", pseudo_learner=LinearRegression())),
    ("H29 msm hazard + L", wide, DW, MSMProjection(msm, regimens={"arm1": 1, "arm0": 0}, horizons=(1, 2, 3)), dict(survival_model="hazard", targeting="one_step", pseudo_learner=LinearRegression())),
    ("H12 sdr + hazard", f, D, EST, dict(method="sdr", survival_model="hazard")),
    ("H12 gcomp + isotonic", f, D, EST, dict(method="gcomp", isotonic=True, pseudo_learner=LinearRegression())),
]
for label, frame, design, est, extra in cases:
    kw = {**base, **extra}
    s = CausalStudy(frame, design=design)
    try:
        s.planned_fits(est, **kw); p = "planned_fits: no refusal"
    except Exception as exc:
        p = f"planned_fits: {type(exc).__name__}"
    try:
        r = s.estimate(est, **kw); out = f"FITTED (no refusal) {list(r.estimates)[:1]}"
    except Exception as exc:
        out = f"{type(exc).__name__}: {str(exc)[:160]}"
    print(f"[{label}] {out} | {p}")
