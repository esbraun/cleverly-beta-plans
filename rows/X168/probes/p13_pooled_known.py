"""X168 probe 13: hazard_pooling='pooled' with saturated learners equals node-wise fits (exact);
declared treatment and censoring probabilities are never replaced by a learner (exact: change the
learner, the estimate must not move); censoring_probabilities on a subset of grid times."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.dummy import DummyClassifier
from cleverly import CausalStudy, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival
from _cells import CellMean, CellClf
warnings.simplefilter("ignore")
GRID = (1, 3, 4, 8)
for causes in (1, 2):
    f, _ = make_point_survival(n=3000, seed=4, n_times=4, grid=GRID, causes=causes)
    lab = {1: "relapse", 2: "death"} if causes == 2 else None
    D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=GRID, causes=lab)
    for model in ("iterated_mean", "hazard"):
        kw = dict(treatment_learner=CellClf(), censoring_learner=CellClf(), cross_fit=False)
        kw.update(dict(outcome_learner=CellMean(), pseudo_learner=CellMean()) if model == "iterated_mean" else dict(outcome_learner=CellClf(), survival_model="hazard", targeting="one_step"))
        a = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=GRID), **kw)
        try:
            b = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=GRID), **kw, hazard_pooling="pooled")
            print(f"causes={causes} {model} pooled vs node: {max(abs(a[k].psi - b[k].psi) for k in a.estimates):.2e}")
        except Exception as exc:
            print(f"causes={causes} {model} pooled:", type(exc).__name__, str(exc)[:250])
# known mechanisms
f, _ = make_point_survival(n=3000, seed=4, n_times=4)
f["p1"] = 0.5; f["p0"] = 0.5   # pretend randomized: true mechanism differs (confounded), the declaration is what is read
f["keep1"] = 0.9; f["keep2"] = 0.85; f["keep3"] = 0.8
for model in ("iterated_mean", "hazard"):
    outs = []
    for tl in (LogisticRegression(max_iter=1000), DummyClassifier(strategy="prior")):
        D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), treatment_probabilities={1: "p1", 0: "p0"}, censoring_probabilities={1.0: "keep1", 2.0: "keep2", 3.0: "keep3"})
        kw = dict(treatment_learner=tl, censoring_learner=tl, cross_fit=False)
        kw.update(dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression()) if model == "iterated_mean" else dict(outcome_learner=LogisticRegression(max_iter=1000), survival_model="hazard", targeting="one_step"))
        try:
            r = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(4,)), **kw)
            outs.append(r["risk_regimen[arm1 @ t=4]"].psi)
        except Exception as exc:
            outs.append(f"{type(exc).__name__}: {str(exc)[:200]}")
    print("known mechanisms", model, outs)
    # partial censoring declaration: learner fills the rest
    D = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), censoring_probabilities={2.0: "keep2"})
    outs = []
    for tl in (LogisticRegression(max_iter=1000), DummyClassifier(strategy="prior")):
        kw = dict(treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=tl, cross_fit=False)
        kw.update(dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression()) if model == "iterated_mean" else dict(outcome_learner=LogisticRegression(max_iter=1000), survival_model="hazard", targeting="one_step"))
        r = CausalStudy(f, design=D).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(4,)), **kw)
        outs.append(r["risk_regimen[arm1 @ t=4]"].psi)
    print("partial censoring declaration (should move: learner fills other nodes)", model, outs)
