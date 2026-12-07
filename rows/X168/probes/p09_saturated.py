"""X168 probe 09: exact identity with saturated cell-mean learners on binary W (C2 exact).
With in-sample saturated nuisances every route must equal the stratified Kaplan-Meier /
Aalen-Johansen g-formula computed by hand, for one cause, two causes and eliminate=."""
import warnings
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from cleverly import CausalStudy, RegimeMean, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")

from _cells import CellMean, CellClf

def hand(frame, grid, causes, eliminate=()):
    """Stratified Aalen-Johansen g-formula, eliminated causes treated as censoring."""
    out = {}
    W = frame[["W1", "W2"]].apply(tuple, axis=1)
    pw = W.value_counts(normalize=True)
    for a in (0.0, 1.0):
        cif = {c: np.zeros(len(grid)) for c in causes}
        for w, p in pw.items():
            sub = frame[(W == w) & (frame.A == a)]
            S = 1.0; acc = {c: 0.0 for c in causes}
            for k, g in enumerate(grid):
                risk = sub[sub.time >= g]
                n = len(risk)
                for c in causes:
                    d = ((risk.time == g) & (risk.event == c)).sum()
                    acc[c] += S * (d / n if n else 0.0)
                dall = ((risk.time == g) & risk.event.isin(causes)).sum()
                S *= 1 - (dall / n if n else 0.0)
                for c in causes:
                    cif[c][k] += p * acc[c]
        out[a] = cif
    return out

for ncause, elim in ((1, ()), (2, ()), (2, ("death",))):
    frame, _ = make_point_survival(n=3000, seed=9, n_times=4, causes=ncause)
    labels = {1: "relapse", 2: "death"} if ncause == 2 else None
    keep = [c for c in ([1, 2] if ncause == 2 else [1]) if not (labels and labels[c] in elim)]
    h = hand(frame if not elim else frame.assign(event=frame.event.where(~frame.event.isin([2]), 0)), (1, 2, 3, 4), keep) if not elim else None
    if elim:
        # eliminated death counts as censoring at that node, ordered before the event: a death at g leaves the risk set at g
        f2 = frame.copy(); dead = f2.event == 2
        h = {}
        W = f2[["W1", "W2"]].apply(tuple, axis=1); pw = W.value_counts(normalize=True)
        for a in (0.0, 1.0):
            cif = np.zeros(4)
            for w, p in pw.items():
                sub = f2[(W == w) & (f2.A == a)]; S = 1.0; acc = 0.0
                for k, g in enumerate((1, 2, 3, 4)):
                    risk = sub[(sub.time > g) | ((sub.time == g) & (sub.event != 2))]
                    n = len(risk); d = ((risk.time == g) & (risk.event == 1)).sum()
                    acc += S * (d / n if n else 0); S *= 1 - (d / n if n else 0); cif[k] += p * acc
            h[a] = {1: cif}
    for model in ("iterated_mean", "hazard"):
        kw = dict(treatment_learner=CellClf(), censoring_learner=CellClf(), cross_fit=False)
        kw.update(dict(outcome_learner=CellMean(), pseudo_learner=CellMean()) if model == "iterated_mean" else dict(outcome_learner=CellClf(), survival_model="hazard", targeting="one_step"))
        if elim: kw["competing_learner"] = CellClf()
        design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), causes=labels, eliminate=elim)
        try:
            r = CausalStudy(frame, design=design).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1, 2, 3, 4)), **kw)
        except Exception as exc:
            print(ncause, elim, model, type(exc).__name__, str(exc)[:300]); continue
        worst = 0.0
        for a, arm in ((1.0, "arm1"), (0.0, "arm0")):
            for c in keep:
                for k in range(4):
                    if ncause == 2 and not elim:
                        name = f"cif_regimen[{arm}, {labels[c]} @ t={k+1}]"
                    elif elim:
                        name = [n for n in r.estimates if n.startswith(f"cif_regimen[{arm}") and f"t={k+1}]" in n or n == f"risk_regimen[{arm} @ t={k+1}]"][0]
                    else:
                        name = f"risk_regimen[{arm} @ t={k+1}]"
                    worst = max(worst, abs(r[name].psi - h[a][c][k]))
        print(f"causes={ncause} eliminate={elim} {model}: max |TMLE - hand g-formula| = {worst:.2e}")
