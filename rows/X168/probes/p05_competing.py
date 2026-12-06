"""X168 probe 05: competing risks on TimeToEvent: truths, incidence_total, rmtl, eliminate, hazard sums."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
LR = LogisticRegression(max_iter=1000)
frame, truth = make_point_survival(n=6000, seed=7, n_times=4, causes=2)
print({k: round(v, 4) for k, v in truth.items()})
design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes={1: "relapse", 2: "death"})
fits = {}
for model in ("iterated_mean", "hazard"):
    kw = dict(treatment_learner=LR, censoring_learner=LR, cross_fit=False)
    kw.update(dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression()) if model == "iterated_mean" else dict(outcome_learner=LR, survival_model="hazard", targeting="one_step"))
    r = CausalStudy(frame, design=design).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), **kw)
    fits[model] = r
    print(model)
    for k, v in truth.items():
        if k in r.estimates:
            e = r[k]; print("  ", k, round(v, 4), round(e.psi, 4), "z=", round((e.psi - v) / e.std_error, 2), e.support.label)
    print(r.incidence_total())
    # rmtl exact
    for cause in ("relapse", "death"):
        l = r.rmtl("arm1", 4, cause)
        hand = sum(r[f"cif_regimen[arm1, {cause} @ t={t}]"].psi for t in (1, 2, 3))
        print("  rmtl", cause, l.name, round(l.psi, 6), "hand", round(hand, 6), l.support.label)
    s = r.rmst("arm1", 4)
    hand = 4 - sum(r[f"cif_regimen[arm1, {c} @ t={t}]"].psi for t in (1, 2, 3) for c in ("relapse", "death"))
    print("  rmst", round(s.psi, 6), "hand", round(hand, 6))
    try:
        print(r.curve(scale="survival"))
    except Exception as exc:
        print("  survival view:", type(exc).__name__, str(exc)[:200])
    print(r.curve()[["estimand", "cause", "time", "psi"]].head(3))
# per-unit hazard sums <= 1
h = fits["hazard"].initial_hazards
print(type(h), [a for a in dir(h) if not a.startswith("_")][:30])
