"""Witness laws W2-W9 of the J1 comparison plan, self-contained (copied from the unit tests'
``_frame``, ``Pick``, ``_instrument`` and ``_heavy_censoring`` at the baseline)."""
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression

from cleverly.datasets import make_point_survival
from cleverly.learners import GLM
from cleverly.longitudinal import LongitudinalData


class Pick(BaseEstimator, ClassifierMixin):
    def __init__(self, columns=(), width=None):
        self.columns = columns
        self.width = width

    def fit(self, X, y, sample_weight=None):
        matrix = np.asarray(X, dtype=float)
        self.model_ = LogisticRegression(max_iter=1000).fit(matrix[:, list(self.columns)], y, sample_weight=sample_weight)
        self.classes_ = self.model_.classes_
        return self

    def predict_proba(self, X):
        return self.model_.predict_proba(np.asarray(X, dtype=float)[:, list(self.columns)])


def _frame(n, seed, p, g, hazard, censoring, n_times=2):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, p))
    a = rng.binomial(1, expit(g(w)))
    time = np.full(n, float(n_times))
    event = np.zeros(n, dtype=int)
    alive = np.ones(n, dtype=bool)
    for k in range(1, n_times + 1):
        hit = alive & (rng.uniform(size=n) < expit(hazard(w, a, k)))
        time[hit], event[hit] = k, 1
        alive &= ~hit
        if k < n_times:
            gone = alive & (rng.uniform(size=n) < expit(censoring(w, a, k)))
            time[gone] = k
            alive &= ~gone
    frame = pd.DataFrame(w, columns=[f"W{i + 1}" for i in range(p)])
    frame["A"], frame["time"], frame["event"] = a, time, event
    return frame


def _data(frame, **kwargs):
    baseline = [c for c in frame.columns if c.startswith("W")]
    return LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A", baseline=baseline, **kwargs)


ARMS = {"a1": 1, "a0": 0}


def _unit(**extra):
    settings = {"selection_folds": 5, "random_state": 0, "reference": "a0"}
    settings.update(extra)
    return settings


def _instrument_frame(n):
    return _frame(n, 11, 4, lambda w: 0.3 * w[:, 1] - 0.3 * w[:, 2] + 2.0 * w[:, 3],
                  lambda w, a, k: -0.5 + 0.8 * w[:, 1] + 0.8 * w[:, 2] - 0.7 * a,
                  lambda w, a, k: -3.0 + 0.0 * a)


def _timing(n, **extra):
    frame, _ = make_point_survival(n=n, seed=20261114, n_times=2)
    data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                               baseline=["W1", "W2"], grid=[1, 2], **extra.pop("data", {}))
    settings = dict(outcome_learner=GLM(family="binomial"), n_folds=3, random_state=20261114, simultaneous=False,
                    horizons=[1, 2], survival_model="hazard", selection_folds=3)
    settings.update(extra)
    return frame, data, settings


def build(case, n):
    if case == "w1":
        _, data, settings = _timing(n)
        return data, {"always": 1, "never": 0}, settings
    if case == "w2":  # the instrument law: restarts (test_check_10)
        return _data(_instrument_frame(n)), ARMS, _unit(outcome_learner=Pick((4,), 5))
    if case == "w3c":  # coarsened ties (descriptive): the scored loss and penalty rounded, both arms
        # A duplicated column would be dropped by the data validation, so the tie comes from a
        # coarsened score instead; the first move in try order must win every tie.
        from cleverly.longitudinal import collaborative

        score = collaborative._HazardSelector.score

        def coarse(self, *args):
            loss, penalty, clipped = score(self, *args)
            return round(loss, -1), round(penalty, 0), clipped

        collaborative._HazardSelector.score = coarse
        return _data(_instrument_frame(n)), ARMS, _unit(outcome_learner=Pick((4,), 5))
    if case == "w4":  # heavy censoring over three nodes, g2 moves
        frame = _frame(n, 12, 4, lambda w: 0.3 * w[:, 0],
                       lambda w, a, k: -0.8 + 0.5 * w[:, 0] + 0.8 * w[:, 2] - 0.5 * a,
                       lambda w, a, k: -1.2 + 1.2 * w[:, 2], n_times=3)
        return _data(frame), ARMS, _unit(outcome_learner=Pick((0, 1, 3, 4), 5))
    if case == "w5":  # observation weights and a declared selection split
        frame, _ = make_point_survival(n=n, seed=20261114, n_times=2)
        frame["wt"] = np.random.default_rng(5).uniform(0.2, 3.0, size=n)
        data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                                   baseline=["W1", "W2"], grid=[1, 2], weights="wt")
        split = np.arange(n) % 4
        settings = dict(outcome_learner=GLM(family="binomial"), n_folds=1, random_state=20261114,
                        simultaneous=False, horizons=[1, 2], survival_model="hazard", selection_split=split, selection_folds=4)
        return data, {"always": 1, "never": 0}, settings
    if case == "w6":
        _, data, settings = _timing(n, penalty=False)
        return data, {"always": 1, "never": 0}, settings
    if case == "w7":  # two regimens on one arm, on W9's separation law: a nonzero double count
        data, _, settings = build("w9", n)
        return data, {"a1": 1, "b1": 1, "a0": 0}, settings
    if case == "w8":
        _, data, settings = _timing(n, n_folds=2)
        return data, {"always": 1, "never": 0}, settings
    if case == "w9":  # near separation in g1: unconverged candidate fits and the warning
        frame = _frame(n, 19, 3, lambda w: 40.0 * w[:, 2],
                       lambda w, a, k: -0.6 + 0.5 * w[:, 0] - 0.5 * a,
                       lambda w, a, k: -2.0 + 0.4 * w[:, 1])
        return _data(frame), ARMS, _unit(outcome_learner=Pick((0, 3), 4), selection_folds=3)
    raise ValueError(case)
