"""X164 p06: SDR compositions against LTMLE and against truth, and the default pseudo learner.

Run from the cleverly-tmle root.  Each composition: SDR and LTMLE on the same frame with the same
learners (both consistent here: correct-ish logistic mechanisms), |SDR - LTMLE| / SE, |SDR - truth|
/ SE, labels.  Asymptotic checks, k = 3.
"""
from __future__ import annotations

import time
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.msm import MSM
from cleverly.datasets import (make_longitudinal, make_longitudinal_competing,
                               make_longitudinal_repeated, make_longitudinal_survival)
from cleverly.longitudinal import LTMLE, SDR
from cleverly import Repeated

warnings.simplefilter("ignore")


def L(est):
    kw = dict(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000),
              censoring_learner=LogisticRegression(max_iter=1000))
    kw["pseudo_learner"] = LinearRegression() if est is SDR else LogisticRegression(max_iter=1000)
    if est is LTMLE:
        kw.pop("pseudo_learner")
    return kw


def compare(name, frame, truth, regimens, fit_kw, est_kw=None):
    out = {}
    for est in (SDR, LTMLE):
        kw = dict(est_kw or {})
        try:
            out[est.__name__] = est(regimens, n_folds=5, random_state=2, simultaneous=False, **L(est), **kw).fit(frame, **fit_kw)
        except Exception as exc:  # noqa: BLE001
            print(f"[{name}] {est.__name__} raised {type(exc).__name__}: {str(exc)[:200]}")
            return
    s, t = out["SDR"], out["LTMLE"]
    worst_lt, worst_truth = 0.0, 0.0
    for k, e in s.estimates.items():
        if k in t.estimates:
            worst_lt = max(worst_lt, abs(e.psi - t.estimates[k].psi) / e.std_error)
        if truth is not None and k in truth:
            worst_truth = max(worst_truth, abs(e.psi - truth[k]) / e.std_error)
    labels = sorted({e.support.label for e in s.estimates.values()})
    rows = sorted({e.support.row for e in s.estimates.values() if e.support.row})
    print(f"[{name}] max |SDR-LTMLE|/SE {worst_lt:.2f}; max |SDR-truth|/SE {worst_truth:.2f}; labels {labels} {rows}")


f, t = make_longitudinal(n=4000, seed=3)
roles = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
compare("end of study", f, dict(t), {"always": 1, "never": 0}, roles)
compare("end of study, msm", f, None, {"always": 1, "never": 0}, roles,
        {"msm": MSM(lambda label, horizon, base: np.column_stack(
            [np.ones(len(base)), np.full(len(base), float(label == "always"))]),
            terms=("(intercept)", "always"), design_kind="known")})
f, t = make_longitudinal_survival(n=4000, seed=3)
compare("survival", f, dict(t), {"always": 1, "never": 0},
        dict(outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"]))
f, t = make_longitudinal_competing(n=4000, seed=3)
compare("competing", f, dict(t), {"always": 1, "never": 0},
        dict(outcome={"relapse": ["R1", "R2"], "death": ["D1", "D2"]}, treatment=["A1", "A2"], baseline=["W1", "W2"],
             time_varying=[[], ["L2"]], censoring=["C1", "C2"]))
f, t = make_longitudinal_repeated(n=4000, seed=3)
compare("repeated", f, dict(t), {"always": 1, "never": 0},
        dict(outcome=Repeated(["Y1", "Y2", "Y3"]), treatment=["A1", "A2", "A3"], baseline=["W"],
             time_varying=[[], ["L2"], ["L3"]], censoring=["C1", "C2", "C3"]))

# The default pseudo learner (no learners passed): resolution and cost at n = 2,000
f, t = make_longitudinal_repeated(n=2000, seed=3)
start = time.perf_counter()
r = SDR({"always": 1, "never": 0}, n_folds=5, random_state=0).fit(
    f, outcome=Repeated(["Y1", "Y2", "Y3"]), treatment=["A1", "A2", "A3"], baseline=["W"],
    time_varying=[[], ["L2"], ["L3"]], censoring=["C1", "C2", "C3"])
print(f"default learners, 3-node repeated, n=2000, 5 folds: {time.perf_counter() - start:.1f} s")
cfg = r.config
for attr in ("pseudo_learner", "outcome_learner"):
    v = getattr(cfg, attr, None)
    print(attr, type(v).__name__, getattr(v, "task", None), getattr(v, "clip", "n/a"))
worst = max(abs(e.psi - t[k]) / e.std_error for k, e in r.estimates.items() if k in t)
print(f"default learners: max |psi-truth|/SE {worst:.2f}")
