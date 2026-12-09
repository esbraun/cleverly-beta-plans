"""Shared helpers for X160 probes. Run with PYTHONPATH=/tmp/x160w/src."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE


def exposures_frame(n: int = 600, m: int = 4, seed: int = 0, effects=None) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 2))
    cols = {"W1": w[:, 0], "W2": w[:, 1]}
    effects = effects if effects is not None else [0.0] * m
    y = 0.3 * w[:, 0] + rng.normal(scale=1.0, size=n)
    for j in range(m):
        p = 1 / (1 + np.exp(-(0.4 * w[:, 0] - 0.3 * w[:, 1] + 0.2 * rng.normal(size=n))))
        x = rng.binomial(1, p)
        cols[f"X{j}"] = x
        y = y + effects[j] * x
    cols["Y"] = y
    return pd.DataFrame(cols)


def tmle(cross_fit: bool = True, seed: int = 1, binary: bool = False) -> TMLE:
    out = LogisticRegression(max_iter=2000) if binary else LinearRegression()
    return TMLE(
        outcome_learner=out,
        treatment_learner=LogisticRegression(max_iter=2000),
        cross_fit=cross_fit,
        simultaneous=False,
        random_state=seed,
        **({"q_bounds": (-8.0, 8.0)} if cross_fit and not binary else {}),
    )


def table(result) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": e.candidate,
                "psi": e.estimate.psi,
                "se": float(e.estimate.variance) ** 0.5,
                "p": e.estimate.pvalue,
                "adj": e.adjusted_pvalue,
            }
            for e in result
        ]
    ).set_index("candidate")
