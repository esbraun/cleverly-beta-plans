"""The assessment probe's longitudinal and hazard calls (external-review/scaling-assessment-
2026-11-14/longitudinal/probe.py), as functions: build(case, n) returns the fit as a callable."""
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.longitudinal import IPSI, LTMLE, SDR
from cleverly.datasets import make_longitudinal


def _cheap():
    return dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
                n_folds=3, random_state=20261114)


def build(case, n):
    rng = np.random.default_rng(20261114)
    rng.normal(size=(n, 4)); rng.binomial(1, 0.5, size=n); rng.binomial(1, 0.5, size=n)  # the probe's point draws
    if case.startswith("long_"):
        mode = case.removeprefix("long_")
        frame, _ = make_longitudinal(n=n, seed=20261114, censoring=False)
        cls = {"tmle": LTMLE, "sdr": SDR, "ipsi": IPSI}[mode]
        regimens = {"always": 1, "never": 0}
        kwargs = dict(_cheap(), simultaneous=False, pseudo_learner=LinearRegression())
        if mode == "ipsi":
            from cleverly.interventions import Incremental
            regimens = {"double": Incremental(2.0), "half": Incremental(0.5)}
        engine = cls(regimens, **kwargs)
        cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
        return lambda: engine.fit(frame, **cols)
    if case in ("hazard", "hazard_t8"):
        from cleverly.datasets import make_point_survival
        from cleverly.longitudinal import LongitudinalData
        times = 8 if case == "hazard_t8" else 2
        grid = list(range(1, times + 1))
        frame, _ = make_point_survival(n=n, seed=20261114, n_times=times)
        data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                                   baseline=["W1", "W2"], grid=grid)
        kwargs = dict(_cheap(), simultaneous=False, horizons=grid, survival_model="hazard",
                      censoring_learner=LogisticRegression(max_iter=1000))
        engine = LTMLE({"always": 1, "never": 0}, **kwargs)
        return lambda: engine.fit(data)
    if case in ("learned", "msm", "mtp"):
        from cleverly.longitudinal import LearnedRegimen
        from cleverly.msm import MSM
        from cleverly.interventions import Shift
        frame, _ = make_longitudinal(n=n, seed=20261114, censoring=False)
        kwargs = dict(_cheap(), simultaneous=False, pseudo_learner=LinearRegression())
        regimens = {"always": 1, "never": 0}
        cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
        if case == "learned":
            regimens = LearnedRegimen()
        if case == "msm":
            def design(label, horizon, frame):
                return np.column_stack((np.ones(len(frame)), np.full(len(frame), {"always": 2.0, "never": 0.0}[label])))
            kwargs["msm"] = MSM(design=design, terms=("intercept", "duration"), design_kind="known")
        if case == "mtp":
            frame["A1"] = 0.4 * np.asarray(frame["W1"]) + rng.normal(size=n)
            frame["L2"] = 0.6 * np.asarray(frame["W1"]) + 0.3 * np.asarray(frame["A1"]) + rng.normal(size=n)
            frame["A2"] = 0.3 * np.asarray(frame["L2"]) + 0.2 * np.asarray(frame["A1"]) + rng.normal(size=n)
            frame["Y"] = rng.binomial(1, expit(-0.4 + 0.3 * np.asarray(frame["A1"]) + 0.4 * np.asarray(frame["A2"]) + 0.3 * np.asarray(frame["L2"])))
            regimens = {"natural": Shift(0.0, cap=None), "up": Shift(0.2, cap=None)}
            cols["continuous_treatment"] = ["A1", "A2"]
            kwargs["density_bins"] = 10
        engine = LTMLE(regimens, **kwargs)
        return lambda: engine.fit(frame, **cols)
    raise ValueError(case)
