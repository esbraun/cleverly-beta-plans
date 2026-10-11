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


def p_to_frame():
    tf = result.to_frame()
    print(tf.to_string())


attempt("to_frame", p_to_frame)


def p_curve():
    print(result.curve().to_string())
    print(result.curve("survival").to_string())


attempt("curve risk/survival", p_curve)


def p_save_load():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "r.joblib"
        result.save(path)
        loaded = cleverly.load(path)
        print("loaded status", [loaded[n].inference for n in flagged])
        print("loaded summary has not reported:", loaded.summary().count("not reported"))


attempt("save/load", p_save_load)


def p_ratio():
    r = result.ratio("risk_regimen[treated @ t=3]", "risk_regimen[control @ t=3]")
    print("rr t=3", r.inference, r.psi)
    r = result.ratio("risk_regimen[treated @ t=2]", "risk_regimen[control @ t=2]", view="survival")
    print("survival rr t=2", r.inference, r.psi)


attempt("ratio", p_ratio)


def p_rmtl():
    r = result.rmtl("control", 3)
    print("rmtl control 3", r.inference)
    r = result.rmst("treated", 2)
    print("rmst treated 2", r.inference)


attempt("rmtl/rmst", p_rmtl)


def p_study_contrast():
    design = TimeToEvent(time="time", event="event", treatment="A", baseline=["W"], grid=[1, 2, 3, 4])
    out = CausalStudy(frame, design=design).estimate(
        RegimeContrast(regimens={"treated": 1, "control": 0}, reference="control"),
        cross_fit=False,
        outcome_learner=LogisticRegression(max_iter=1000),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
    )
    print("study contrast estimates", {k: v.inference for k, v in out.estimates.items()})
    print("bands", None if out.simultaneous is None else list(out.simultaneous.bands))
    print(out.summary()[:1500])


attempt("CausalStudy TimeToEvent RegimeContrast", p_study_contrast)


def p_study_mean():
    design = TimeToEvent(time="time", event="event", treatment="A", baseline=["W"], grid=[1, 2, 3, 4])
    out = CausalStudy(frame, design=design).estimate(
        RegimeMean(regimens={"treated": 1, "control": 0}),
        cross_fit=False,
        outcome_learner=LogisticRegression(max_iter=1000),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
    )
    print("study mean estimates", {k: v.inference for k, v in out.estimates.items()})


attempt("CausalStudy TimeToEvent RegimeMean", p_study_mean)


def p_incidence_total():
    cframe = frame_of(causes=True)
    cdata = data_of(cframe, causes={1: "relapse", 2: "death"})
    cres = estimator(n_folds=1).fit(cdata)
    cflag = [k for k, v in cres.estimates.items() if not v.supplies_inference]
    print("competing flagged", cflag)
    print("fit status", cres.inference_status)
    print(cres.incidence_total().to_string())


attempt("incidence_total competing", p_incidence_total)


def p_bootstrap():
    bres = estimator(n_folds=1, n_bootstrap=20).fit(data_of(frame))
    text = bres.summary()
    tail = text[text.index("full-refit bootstrap"):]
    print(tail[:1500])
    print(bres.to_frame().columns.tolist())


attempt("bootstrap", p_bootstrap)


def p_crossfit():
    cres = estimator(n_folds=2).fit(data_of(frame))
    print("crossfit flagged", [k for k, v in cres.estimates.items() if not v.supplies_inference])


attempt("cross-fitted flagged", p_crossfit)


def p_cluster():
    cdata = LongitudinalData.from_time_to_event(
        frame.assign(cid=np.arange(len(frame)) % 12), time="time", event="event", treatment="A",
        baseline=["W"], grid=[1, 2, 3, 4], id="cid",
    )
    cres = estimator(n_folds=1).fit(cdata)
    print("cluster statuses", sorted({v.inference for v in cres.estimates.values()}))
    print("fit status", cres.inference_status)


attempt("few clusters + constant node", p_cluster)


def p_assess():
    report = result.assess(include_refits=False, include_retargets=False)
    print(type(report).__name__)
    text = str(report.summary()) if hasattr(report, "summary") else str(report)
    print(text[:3000])


attempt("assess", p_assess)


def p_end_of_study():
    from cleverly.datasets import make_longitudinal

    eframe, _ = make_longitudinal(n=400, seed=3)
    always = (eframe["A1"] == 1) & (eframe["A2"] == 1)
    eframe.loc[always, "Y"] = 0
    est = LTMLE(
        {"always": 1, "never": 0},
        n_folds=1,
        outcome_learner=LogisticRegression(max_iter=1000),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
        random_state=0,
    )
    eres = est.fit(
        eframe, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
        time_varying=[[], ["L2"]], censoring=["C1", "C2"],
    )
    print("end-of-study statuses", {k: v.inference for k, v in eres.estimates.items()})
    print("Y unique", sorted(eframe["Y"].dropna().unique())[:5])


attempt("end-of-study all-zero arm", p_end_of_study)
