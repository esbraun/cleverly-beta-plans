"""Shared law and helpers for X157 probes (pinned main in progress.md)."""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly as cv
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental


def expit(x):
    return 1 / (1 + np.exp(-x))


def point_law(n: int, seed: int = 0, *, arms: int = 2, overlap: float = 1.0, outcome: str = "binary"):
    """W1..W3; A binary (or 3 arms); Y binary or continuous. Returns frame and true g, Q."""
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, 3))
    if arms == 2:
        g1 = expit(overlap * (0.8 * W[:, 0] - 0.5 * W[:, 1]))
        A = rng.binomial(1, g1)
        g = np.column_stack([1 - g1, g1])
    else:
        lin = np.column_stack([np.zeros(n), overlap * 0.7 * W[:, 0], overlap * (-0.6 * W[:, 1] + 0.3)])
        g = np.exp(lin) / np.exp(lin).sum(1, keepdims=True)
        A = np.array([rng.choice(arms, p=row) for row in g])
    Qs = []
    for a in range(arms):
        lin = -0.3 + 0.7 * a + 0.5 * W[:, 0] + 0.4 * W[:, 2] - 0.3 * a * W[:, 1]
        Qs.append(expit(lin) if outcome == "binary" else lin)
    Q = np.column_stack(Qs)
    QA = Q[np.arange(n), A]
    Y = rng.binomial(1, QA) if outcome == "binary" else QA + rng.normal(size=n)
    frame = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "A": A, "Y": Y})
    return frame, g, Q


def truth(g, Q, factors):
    f = np.asarray(factors, float)
    q = g * f / (g @ f)[:, None]
    return float((q * Q).sum(1).mean())


def fit(frame, tilts, *, cross_fit=False, treatment="A", outcome_learner=None, **extra):
    config = dict(
        outcome_learner=outcome_learner or LogisticRegression(C=1e6, max_iter=1000),
        treatment_learner=LogisticRegression(C=1e6, max_iter=1000),
        cross_fit=cross_fit,
        incremental=list(tilts),
        estimands="all",
        random_state=0,
    )
    config.update(extra)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return TMLE(**config).fit(frame, outcome="Y", treatment=treatment, covariates=["W1", "W2", "W3"]).single()


def est(result):
    return {k: (float(v.psi), float(v.std_error)) for k, v in result.estimates.items()}
