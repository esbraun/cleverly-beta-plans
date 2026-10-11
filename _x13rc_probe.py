"""Review probe for PR #274 (constant_node_plugin propagation). Not committed anywhere."""

from __future__ import annotations

import sys
import tempfile
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
from cleverly.longitudinal import LTMLE, LongitudinalData

print("cleverly", cleverly.__file__)
assert "beta-x13" in cleverly.__file__

warnings.simplefilter("ignore")


def frame_of(n: int = 600, seed: int = 1, causes: bool = False) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w = rng.integers(0, 2, n)
    a = rng.binomial(1, 0.5, n)
    time = rng.integers(1, 5, n).astype(float)
    event = rng.binomial(1, 0.6, n)
    event[(a == 0) & (time <= 2)] = 0
    if causes:
        # cause 2 only at times >= 3 in arm 0; cause 1 elsewhere
        kind = rng.integers(1, 3, n)
        event = np.where(event == 1, kind, 0)
        event[(a == 0) & (time <= 2)] = 0
    return pd.DataFrame({"time": time, "event": event, "A": a, "W": w})


def data_of(frame: pd.DataFrame, **kwargs) -> LongitudinalData:
    return LongitudinalData.from_time_to_event(
        frame, time="time", event="event", treatment="A", baseline=["W"], grid=[1, 2, 3, 4],
        **kwargs,
    )


def estimator(**kwargs) -> LTMLE:
    return LTMLE(
        {"treated": 1, "control": 0},
        outcome_learner=LogisticRegression(max_iter=1000),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
        random_state=0,
        **kwargs,
    )


def section(title: str):
    print("\n=====", title)


def attempt(title, fn):
    section(title)
    try:
        fn()
    except Exception as error:  # noqa: BLE001
        print("RAISED", type(error).__name__, str(error)[:400])
        traceback.print_exc(limit=4, file=sys.stdout)


frame = frame_of()
result = estimator(n_folds=1).fit(data_of(frame))
flagged = [k for k, v in result.estimates.items() if not v.supplies_inference]
print("flagged", flagged)
print("fit status", result.inference_status)


design = TimeToEvent(time="time", event="event", treatment="A", baseline=["W"], grid=[1, 2, 3, 4])
kw = dict(
    cross_fit=False,
    outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    censoring_learner=LogisticRegression(max_iter=1000),
)


def show(out):
    print("statuses", {k: v.inference for k, v in out.estimates.items()})
    print("bands", None if out.simultaneous is None else sorted(out.simultaneous.bands))
    if out.simultaneous is not None:
        bad = [k for k in out.simultaneous.bands if not out.estimates[k].supplies_inference]
        print("flagged in band", bad)
        print("band keys subset of estimates", set(out.simultaneous.bands) <= set(out.estimates))
    text = out.summary()
    print("summary 'not reported' count", text.count("not reported"))


attempt("CausalStudy RegimeContrast", lambda: show(CausalStudy(frame, design=design).estimate(
    RegimeContrast(regimens={"treated": 1, "control": 0}, reference="control"), **kw)))
attempt("CausalStudy RegimeMean", lambda: show(CausalStudy(frame, design=design).estimate(
    RegimeMean(regimens={"treated": 1, "control": 0}), **kw)))
attempt("CausalStudy RegimeMean control only", lambda: show(CausalStudy(frame, design=design).estimate(
    RegimeMean(regimens={"control": 0}), **kw)))
attempt("CausalStudy RegimeContrast reference treated", lambda: show(CausalStudy(frame, design=design).estimate(
    RegimeContrast(regimens={"treated": 1, "control": 0}, reference="treated"), **kw)))


def p_total():
    cframe = frame_of(causes=True)
    cdata = data_of(cframe, causes={1: "relapse", 2: "death"})
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        cres = estimator(n_folds=1).fit(cdata)
    print("warnings:", [str(w.message)[:300] for w in caught if "constant" in str(w.message)])
    print("competing flagged", [k for k, v in cres.estimates.items() if not v.supplies_inference])
    print("fit status", cres.inference_status)
    print(cres.incidence_total().to_string())
    print(cres.curve().to_string())
    a = cres.assess()
    print([line for line in str(a).splitlines() if "constant" in line.lower() or "parameter(s)" in line][:5])


attempt("incidence_total competing", p_total)


def p_cluster_total():
    cframe = frame_of(causes=True).assign(cid=lambda d: np.arange(len(d)) % 12)
    cdata = LongitudinalData.from_time_to_event(
        cframe, time="time", event="event", treatment="A", baseline=["W"], grid=[1, 2, 3, 4],
        id="cid", causes={1: "relapse", 2: "death"},
    )
    cres = estimator(n_folds=1).fit(cdata)
    print("fit status", cres.inference_status)
    print(cres.incidence_total().to_string())


attempt("incidence_total few clusters", p_cluster_total)
