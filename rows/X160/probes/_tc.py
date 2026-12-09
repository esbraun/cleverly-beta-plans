"""Shared targeting-curve helpers (X160)."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Modifiers


def tc_frame(n, seed, extra=None):
    """tau(W1) = 1 + W1, W1 ~ U(-1, 1): ATE 1, TOC(q) = 1 - q, AUTOC 1/2, Qini 1/6."""
    rng = np.random.default_rng(seed)
    w1, w2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
    a = rng.binomial(1, 0.5, n)
    y = w2 + a * (1 + w1) + rng.normal(0, 0.5, n)
    f = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "S": w1,
                      "R": rng.uniform(size=n)})
    return f


def effect_of(frame, adjustment=("W1", "W2", "R"), modifiers=("W1", "R")):
    study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A",
                                                     adjustment=adjustment))
    return study.identify(ConditionalContrast(Modifiers(list(modifiers))))


FIT = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
           outcome_by_arm=True, q_bounds=(-6.0, 7.0))


def curve(effect, column="S", computed_from=("W1",), **kw):
    args = dict(score_kind="external", n_half_samples=200, random_state=0, **FIT)
    args.update(kw)
    return effect.targeting_curve(column, computed_from=list(computed_from), **args)
