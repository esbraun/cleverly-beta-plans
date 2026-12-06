"""X168 probe 10: survival view of levels and contrasts, ratio views by hand, stored vs derived RMST
on a non-unit grid, string covariates on point TMLE vs TimeToEvent."""
import warnings
import numpy as np, pandas as pd
from scipy.stats import norm
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent, PointTreatment, ATE
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
IM = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
GRID = (1, 3, 4, 8)
frame, _ = make_point_survival(n=2000, seed=2, n_times=4, grid=GRID)
D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=GRID)
r = CausalStudy(frame, design=D).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=GRID, restricted_horizons=(4, 8)), **IM)
c = r.curve(); s = r.curve(scale="survival")
for (_, a), (_, b) in zip(c.iterrows(), s.iterrows()):
    assert abs(b.psi - (1 - a.psi)) < 1e-12 and abs(b.ci_lower - (1 - a.ci_upper)) < 1e-12 and abs(b.ci_upper - (1 - a.ci_lower)) < 1e-12, (a, b)
print("level survival view mirrors: ok")
F1, F0 = r["risk_regimen[arm1 @ t=4]"], r["risk_regimen[arm0 @ t=4]"]
rr = r.ratio(F1.name, F0.name); sr = r.ratio(F1.name, F0.name, view="survival"); orr = r.ratio(F1.name, F0.name, kind="or")
print("RR", rr.psi, F1.psi / F0.psi, "SR", sr.psi, (1 - F1.psi) / (1 - F0.psi), "OR", orr.psi, (F1.psi / (1 - F1.psi)) / (F0.psi / (1 - F0.psi)))
# log-scale interval by hand from the ICs
ic1, ic0 = F1.influence_curve, F0.influence_curve
g = ic1 / F1.psi - ic0 / F0.psi; se = np.sqrt(np.mean(g ** 2) / len(g)) if abs(np.mean(g)) < 1e-6 else np.std(g) / np.sqrt(len(g))
print("RR CI", rr.ci, "hand", tuple(np.exp(np.log(F1.psi / F0.psi) + np.array([-1, 1]) * norm.ppf(0.975) * se)))
for tau in (4, 8):
    stored = r.rmst("arm1", tau)
    risks = [r[f"risk_regimen[arm1 @ t={i+1}]"].psi for i in range(4)]
    m = GRID.index(tau); handv = GRID[0] + sum((GRID[k + 1] - GRID[k]) * (1 - risks[k]) for k in range(m))
    print("rmst stored", tau, stored.name, stored.psi, "hand", handv, "se", stored.std_error)
rc = CausalStudy(frame, design=D).estimate(RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=GRID), **IM)
c = rc.curve(); s = rc.curve(scale="survival")
for (_, a), (_, b) in zip(c.iterrows(), s.iterrows()):
    assert abs(b.psi + a.psi) < 1e-12 and abs(b.ci_lower + a.ci_upper) < 1e-12, (a, b)
print("contrast survival view negates and swaps: ok")
# string covariate
g = frame.copy(); g["W1s"] = np.where(g["W1"] > 0, "hi", "lo")
g["Y"] = ((g.event == 1) & (g.time <= 4)).astype(int)
for label, fn in (("point", lambda: CausalStudy(g, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1s", "W2"))).estimate(ATE(), outcome_learner=LR, treatment_learner=LR, cross_fit=False)),
                  ("TimeToEvent", lambda: CausalStudy(g, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1s", "W2"), grid=GRID)).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(4,)), **IM))):
    try: fn(); print(label, "string covariate OK")
    except Exception as exc: print(label, "string covariate", type(exc).__name__, str(exc)[:200])
