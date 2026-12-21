"""X310 pilot P (plan rev 5, section 5.1): two-fold single-split coverage at n = 500.

Scratch driver. It is not a declaration and gates nothing. It runs against a pinned
cleverly-tmle checkout (the runner brief names the commit) with ``PYTHONPATH=src:.`` so it can
import the library and the test laws (``tests.discrete_law_longitudinal``,
``tests.discrete_law_longitudinal_ipsi``, ``tests.studies.blip_projection``).

Cells: estimator x nuisance arm.

==========  =================================================  ==============================
estimator   correctly specified arm (``cs``)                     adaptive arm (``ad``)
==========  =================================================  ==============================
tmle        ``make_binary_outcome``, GLM(binomial) for g and Q   ``make_nonlinear_bounded``,
                                                                 ``q_bounds=(0, 1)``, L-pt
ltmle, sdr  finite law ``tests.discrete_law_longitudinal``,     ``make_longitudinal(censoring=
            ``CellMeans`` for every nuisance                    True)``, L-long
ipsi        the same finite law, ``CellMeans``; truths of       ``make_longitudinal``, L-long;
            ``tests.discrete_law_longitudinal_ipsi``           truths by Gauss-Hermite
blip        law P, saturated fits (``p_cf``'s learners)          law N, ``study_super_learner()``
==========  =================================================  ==============================

Estimands: tmle ``ate``; ltmle and sdr ``ey_regimen[always]`` and
``ate_regimen[always vs never]``; ipsi ``ey_regimen[double]`` and
``ate_regimen[double vs natural]`` (``Incremental(2.0)`` at both nodes against the natural
course); blip every reported coefficient.

Fits per draw (common data, separate partitions): k10 at splits s0, s1; k5 at s0, s1; k2 at
s0..s4; and on draws 0..19 only, k2r11 (``n_folds=2, repeats=11``; not blip), timed.
``random_state`` seeds the partition and the learners; each (K, split) has its own named
seed, so the fits share the draw and not a partition.

Seeds: ``SeedSequence((SEED, stage, estimator, arm, draw[, K, split, repeats]))``, stage 1
for data and 2 for fits; the smoke uses its own stage (3, 4), so smoke draws are not pilot
draws.

Output: one JSON per (cell, draw) at ``<output>/records/<cell>/<draw>.json``, written
atomically (``.partial`` then rename). A rerun skips every present file, so a relaunch
resumes. ``<output>/run.json`` records the configuration and environment;
``<output>/done.json`` is written when every task of the shard is present.

Usage::

    python rows/X310/pilot/x310_pilot.py run --output DIR [--shard i/m] [--jobs J]
        [--draws 300] [--cells tmle:cs,...] [--smoke]
    python rows/X310/pilot/x310_pilot.py truths     # print the truths and self-checks
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import time
import traceback
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.special import expit

SEED = 20261221310
N = 500
DRAWS = 300
R11_DRAWS = 20
ESTIMATORS = ("tmle", "ltmle", "sdr", "ipsi", "blip")
ARMS = ("cs", "ad")
CELLS = tuple(f"{e}:{a}" for e in ESTIMATORS for a in ARMS)
#: (name, n_folds, split, repeats)
FITS = (
    ("k10", 10, 0, 1),
    ("k10", 10, 1, 1),
    ("k5", 5, 0, 1),
    ("k5", 5, 1, 1),
    *(("k2", 2, s, 1) for s in range(5)),
)
R11_FIT = ("k2r11", 2, 0, 11)
#: Seconds per draw (no k2r11) from the 2026-12-21 smoke on a 4-core cloud session, 4 jobs;
#: used to order the pool (heaviest first) and in the brief's estimate.
COST = {
    "tmle:cs": 0.2,
    "tmle:ad": 44,
    "ltmle:cs": 0.6,
    "ltmle:ad": 122,
    "sdr:cs": 0.8,
    "sdr:ad": 170,
    "ipsi:cs": 1.2,
    "ipsi:ad": 187,
    "blip:cs": 1.4,
    "blip:ad": 196,
}

SEQ_COLUMNS_FINITE = {
    "outcome": "Y",
    "treatment": ["A1", "A2"],
    "baseline": ["W"],
    "time_varying": [[], ["L2"]],
    "censoring": ["C1", "C2"],
}
SEQ_COLUMNS_LONG = {
    "outcome": "Y",
    "treatment": ["A1", "A2"],
    "baseline": ["W1", "W2"],
    "time_varying": [[], ["L2"]],
    "censoring": ["C1", "C2"],
}
STATIC_ESTIMANDS = ("ey_regimen[always]", "ate_regimen[always vs never]")
IPSI_ESTIMANDS = ("ey_regimen[double]", "ate_regimen[double vs natural]")
DELTA = 2.0


def _seed(*parts: int) -> int:
    return int(np.random.SeedSequence((SEED, *parts)).generate_state(1)[0] % (2**31 - 1))


def data_seed(cell: str, draw: int, smoke: bool = False) -> int:
    est, arm = cell.split(":")
    return _seed(3 if smoke else 1, ESTIMATORS.index(est), ARMS.index(arm), draw)


def fit_seed(cell: str, draw: int, k: int, split: int, repeats: int, smoke: bool = False) -> int:
    est, arm = cell.split(":")
    return _seed(4 if smoke else 2, ESTIMATORS.index(est), ARMS.index(arm), draw, k, split, repeats)


# ------------------------------------------------------------------------------- learners


def _booster(kind: str, seed: int) -> Any:
    from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

    options = {
        "max_depth": 2,
        "learning_rate": 0.05,
        "max_iter": 300,
        "l2_regularization": 1.0,
        "min_samples_leaf": 20,
        "early_stopping": True,
        "validation_fraction": 0.2,
        "n_iter_no_change": 20,
        "max_bins": 32,
        "random_state": seed,
    }
    if kind == "classifier":
        return HistGradientBoostingClassifier(**options)
    return HistGradientBoostingRegressor(**options)


def library(kind: str, seed: int) -> Any:
    """L-pt and L-long: main-terms GLM, degree-2 (pairwise products and squares), a cubic
    spline in every column (knots at the quartiles) and the shallow early-stopped booster.

    The booster bins every column at 32 quantile bins: with the default 255 bins, a 250-row
    training fold bins at its distinct values while a 450-row fold bins at weighted quantiles,
    so the learner would change with K (and the weighted-quantile binning cost 5-10x the
    time). The degree-2 and spline members are ridge-penalized (``C = 1`` logistic, ``alpha = 1``
    least squares, standardized columns): the unpenalized degree-2 and spline logistic GLMs
    separated at 250 training rows in the probe and were dropped from the ensemble.
    """
    from sklearn.linear_model import LogisticRegression, Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler

    from cleverly.learners import GLM, SuperLearner

    if kind == "classifier":
        members = [
            GLM(family="binomial"),
            make_pipeline(
                StandardScaler(), PolynomialFeatures(2), LogisticRegression(C=1.0, max_iter=2000)
            ),
            make_pipeline(
                SplineTransformer(degree=3, n_knots=5, knots="quantile"),
                LogisticRegression(C=1.0, max_iter=2000),
            ),
            _booster("classifier", seed),
        ]
        return SuperLearner(members, task="classification", random_state=seed)
    members = [
        GLM(family="gaussian"),
        make_pipeline(StandardScaler(), PolynomialFeatures(2), Ridge(alpha=1.0)),
        make_pipeline(SplineTransformer(degree=3, n_knots=5, knots="quantile"), Ridge(alpha=1.0)),
        _booster("regressor", seed),
    ]
    return SuperLearner(members, task="regression", random_state=seed)


# ---------------------------------------------------------------------------- point laws


def _point_dgp(arm: str) -> Any:
    from cleverly.datasets import synthetic

    return synthetic.binary_outcome_dgp() if arm == "cs" else synthetic.nonlinear_bounded_dgp()


def draw_point(arm: str, seed: int) -> tuple[pd.DataFrame, dict[str, float]]:
    from cleverly.datasets.synthetic import make_binary_outcome, make_nonlinear_bounded

    make = make_binary_outcome if arm == "cs" else make_nonlinear_bounded
    frame, truth = make(N, seed=seed, backend="pandas")
    return frame, {"ate": float(truth["ate"])}


def fit_point(arm: str, frame: pd.DataFrame, k: int, repeats: int, seed: int) -> Any:
    from cleverly.estimators.tmle import TMLE
    from cleverly.learners import GLM

    covariates = [c for c in frame.columns if c.startswith("W")]
    if arm == "cs":
        learners = {
            "outcome_learner": GLM(family="binomial"),
            "treatment_learner": GLM(family="binomial"),
        }
        extra: dict[str, Any] = {}
    else:
        learners = {
            "outcome_learner": library("regressor", seed),
            "treatment_learner": library("classifier", seed),
        }
        extra = {"q_bounds": (0.0, 1.0)}
    est = TMLE(
        **learners,
        n_folds=k,
        repeats=repeats,
        random_state=seed,
        estimands=["ate"],
        **extra,
    )
    return est.fit(frame, outcome="Y", treatment="A", covariates=covariates)


def point_nuisance(arm: str, result: Any, frame: pd.DataFrame) -> dict[str, float]:
    """RMSE ingredients of the doubly robust remainder (plan 5, "Rate reading")."""
    dgp = _point_dgp(arm)
    w = frame[[c for c in frame.columns if c.startswith("W")]].to_numpy(float)
    r = result.single()
    nu = r.nuisance
    g1_hat = np.asarray(nu.propensity.arm(1.0), dtype=float)
    g1 = np.asarray(dgp.propensity(w), dtype=float)
    out: dict[str, float] = {"rmse_g": _rmse(g1_hat, g1)}
    for a in (0.0, 1.0):
        ga_hat = g1_hat if a == 1.0 else 1.0 - g1_hat
        ga = g1 if a == 1.0 else 1.0 - g1
        q_hat = np.asarray(nu.outcome.arms[a], dtype=float)
        q = np.asarray(dgp.outcome_mean(w, a, None), dtype=float)
        tag = int(a)
        out[f"ratio_err_a{tag}"] = _rmse((ga_hat - ga) / ga_hat, 0.0)
        out[f"rmse_q_a{tag}"] = _rmse(q_hat, q)
    return out


def _rmse(found: Any, truth: Any) -> float:
    found = np.asarray(found, dtype=float)
    diff = found - truth
    diff = diff[np.isfinite(diff)]
    return float(np.sqrt(np.mean(diff**2))) if diff.size else float("nan")


# ---------------------------------------------------------------------- sequential laws


def draw_finite(seed: int) -> pd.DataFrame:
    from tests import discrete_law_longitudinal as law

    cells = np.random.default_rng(seed).choice(len(law.SUPPORT), size=N, p=law.PROBS)
    names = ("W", "A1", "C1", "L2", "A2", "C2", "Y")
    return pd.DataFrame(
        {
            name: np.array(
                [np.nan if point[i] is None else float(point[i]) for point in law.SUPPORT]
            )[cells]
            for i, name in enumerate(names)
        }
    )


def finite_truths(est: str) -> dict[str, float]:
    if est == "ipsi":
        from tests import discrete_law_longitudinal_ipsi as law

        return {name: float(law.TRUTH[name]) for name in IPSI_ESTIMANDS}
    from tests import discrete_law_longitudinal as law

    return {name: float(law.TRUTH[name]) for name in STATIC_ESTIMANDS}


def _gh(nodes: int = 48) -> tuple[np.ndarray, np.ndarray]:
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    return x, w / w.sum()


def _long_q2(w1: Any, w2: Any, l2: Any, a1: Any, a2: Any) -> np.ndarray:
    from cleverly.datasets.longitudinal import _outcome_probability

    return np.asarray(_outcome_probability(w1, w2, l2, a1, a2), dtype=float)


def _long_l2_mean(w1: Any, a1: Any) -> np.ndarray:
    from cleverly.datasets.longitudinal import _L2

    return _L2["w1"] * np.asarray(w1, dtype=float) + _L2["a1"] * np.asarray(a1, dtype=float)


def long_g1(w1: Any, w2: Any) -> np.ndarray:
    return expit(0.3 * np.asarray(w1) - 0.4 * np.asarray(w2))


def long_c1(w1: Any, a1: Any) -> np.ndarray:
    return expit(2.2 + 0.3 * np.asarray(w1) - 0.3 * np.asarray(a1))


def long_g2(w2: Any, a1: Any, l2: Any) -> np.ndarray:
    return expit(0.5 * np.asarray(l2) + 0.6 * np.asarray(a1) - 0.2 * np.asarray(w2))


def long_c2(l2: Any) -> np.ndarray:
    return expit(2.4 + 0.2 * np.asarray(l2))


def _tilt(g: Any, delta: float) -> np.ndarray:
    g = np.asarray(g, dtype=float)
    return delta * g / (delta * g + 1.0 - g)


def long_q2_plan(w1: Any, w2: Any, a1: Any, l2: Any, plan: Any) -> np.ndarray:
    """``m_2(H_2)``: the node-2 regression averaged over the plan's node-2 arm."""
    if plan in (0, 1):
        return _long_q2(w1, w2, l2, a1, float(plan))
    q = _tilt(long_g2(w2, a1, l2), float(plan[1]))
    return q * _long_q2(w1, w2, l2, a1, 1.0) + (1.0 - q) * _long_q2(w1, w2, l2, a1, 0.0)


def long_q1(w1: Any, w2: Any, a1: Any, plan: Any, nodes: int = 40) -> np.ndarray:
    """``Q_1(a_1, W) = E[m_2(H_2) | W, A_1 = a_1]`` by Gauss-Hermite over ``L_2``'s noise."""
    x, wt = _gh(nodes)
    w1 = np.asarray(w1, dtype=float)[:, None]
    w2 = np.asarray(w2, dtype=float)[:, None]
    a1 = np.broadcast_to(np.asarray(a1, dtype=float), w1.shape[:1])[:, None]
    l2 = _long_l2_mean(w1, a1) + x[None, :]
    return (long_q2_plan(w1, w2, a1, l2, plan) * wt[None, :]).sum(axis=1)


@cache
def long_truth(plan: Any) -> float:
    """``E[Y]`` under ``plan`` with censoring removed: a static ``0``/``1``, or ``("tilt",
    delta)`` at both nodes, by a product Gauss-Hermite rule over ``W1``, ``W2`` and ``L2``."""
    x, wt = _gh(48)
    w1, w2 = (a.ravel() for a in np.meshgrid(x, x, indexing="ij"))
    mass = np.outer(wt, wt).ravel()
    if plan in (0, 1):
        return float(np.sum(mass * long_q1(w1, w2, np.full_like(w1, plan), plan, nodes=48)))
    delta = float(plan[1])
    q1 = _tilt(long_g1(w1, w2), delta)
    value = q1 * long_q1(w1, w2, np.ones_like(w1), plan, 48) + (1.0 - q1) * long_q1(
        w1, w2, np.zeros_like(w1), plan, 48
    )
    return float(np.sum(mass * value))


def long_truths(est: str) -> dict[str, float]:
    if est == "ipsi":
        double = long_truth(("tilt", DELTA))
        natural = long_truth(("tilt", 1.0))
        return {IPSI_ESTIMANDS[0]: double, IPSI_ESTIMANDS[1]: double - natural}
    always, never = long_truth(1), long_truth(0)
    return {STATIC_ESTIMANDS[0]: always, STATIC_ESTIMANDS[1]: always - never}


def draw_long(seed: int) -> pd.DataFrame:
    from cleverly.datasets import make_longitudinal

    frame, _ = make_longitudinal(N, seed=seed, censoring=True, backend="pandas")
    return frame


def regimens(est: str) -> tuple[dict[str, Any], str]:
    if est == "ipsi":
        from cleverly.interventions import Incremental

        return (
            {
                "natural": (Incremental(1.0), Incremental(1.0)),
                "double": (Incremental(DELTA), Incremental(DELTA)),
            },
            "natural",
        )
    return {"never": 0, "always": 1}, "never"


def fit_sequential(est: str, arm: str, frame: pd.DataFrame, k: int, repeats: int, seed: int) -> Any:
    from cleverly.longitudinal import IPSI, LTMLE, SDR

    cls = {"ltmle": LTMLE, "sdr": SDR, "ipsi": IPSI}[est]
    regs, reference = regimens(est)
    if arm == "cs":
        from tests.discrete_law_longitudinal import CellMeans

        learners = {
            "outcome_learner": CellMeans(),
            "pseudo_learner": CellMeans(),
            "treatment_learner": CellMeans(),
            "censoring_learner": CellMeans(),
        }
        columns = SEQ_COLUMNS_FINITE
    else:
        learners = {
            "outcome_learner": library("classifier", seed),
            "pseudo_learner": library("regressor", seed),
            "treatment_learner": library("classifier", seed),
            "censoring_learner": library("classifier", seed),
        }
        columns = SEQ_COLUMNS_LONG
    est_obj = cls(
        regs,
        reference=reference,
        n_folds=k,
        repeats=repeats,
        simultaneous=False,
        random_state=seed,
        **learners,
    )
    return est_obj.fit(frame, **columns)


def _step(fit: Any, time_: int) -> Any:
    return next(s for s in fit.steps if s.time == time_)


def sequential_nuisance(est: str, result: Any, frame: pd.DataFrame) -> dict[str, float]:
    """Adaptive arm: per regimen and node, the mechanism error (the RMSE of ``(G_hat - G) /
    G_hat`` for a static regimen, of the cumulative tilted ratio ``r_hat - r`` for IPSI) and
    the outcome regression's RMSE, against ``make_longitudinal``'s exact conditionals."""
    w1, w2, a1, l2, a2 = (frame[c].to_numpy(float) for c in ("W1", "W2", "A1", "L2", "A2"))
    c1_obs = frame["C1"].to_numpy(float) == 1.0
    m = result.mechanism
    g1_hat = np.asarray(m.treatment_observed[0], dtype=float)[:, 1]
    g2_hat = np.asarray(m.treatment_observed[1], dtype=float)[:, 1]
    c1_hat = np.asarray(m.censoring_observed[0], dtype=float)
    c2_hat = np.asarray(m.censoring_observed[1], dtype=float)
    g1, c1 = long_g1(w1, w2), long_c1(w1, a1)
    l2f = np.nan_to_num(l2)
    g2, c2 = long_g2(w2, a1, l2f), long_c2(l2f)
    out: dict[str, float] = {
        "rmse_g1": _rmse(g1_hat, g1),
        "rmse_c1": _rmse(c1_hat, c1),
        "rmse_g2": _rmse(g2_hat[c1_obs], g2[c1_obs]),
        "rmse_c2": _rmse(c2_hat[c1_obs], c2[c1_obs]),
    }
    for label, fit in result.fits.items():
        s1, s2 = _step(fit, 1), _step(fit, 2)
        at2 = np.asarray(s2.at_risk, dtype=bool)
        if est == "ipsi":
            delta = DELTA if label == "double" else 1.0
            plan: Any = ("tilt", delta)
            a1o = np.nan_to_num(a1)
            a2o = np.nan_to_num(a2)

            def ratio(g: Any, a: Any, d: float = delta) -> np.ndarray:
                q = _tilt(g, d)
                return np.where(a == 1.0, q / g, (1.0 - q) / (1.0 - g))

            r1_hat = ratio(g1_hat, a1o) / c1_hat
            r1 = ratio(g1, a1o) / c1
            r2_hat = r1_hat * ratio(g2_hat, a2o) / c2_hat
            r2 = r1 * ratio(g2, a2o) / c2
            out[f"{label}_mech_err_n1"] = _rmse(r1_hat - r1, 0.0)
            out[f"{label}_mech_err_n2"] = _rmse((r2_hat - r2)[c1_obs], 0.0)
            by1 = np.asarray(s1.initial_by_arm, dtype=float)
            by2 = np.asarray(s2.initial_by_arm, dtype=float)
            q1_true = np.column_stack([long_q1(w1, w2, np.full_like(w1, a), plan) for a in (0, 1)])
            q2_true = np.column_stack([_long_q2(w1, w2, l2f, a1, float(a)) for a in (0, 1)])
            out[f"{label}_rmse_q1"] = _rmse(by1, q1_true)
            out[f"{label}_rmse_q2"] = _rmse(by2[c1_obs], q2_true[c1_obs])
        else:
            d = 1.0 if label == "always" else 0.0
            ga1_hat = g1_hat if d == 1.0 else 1.0 - g1_hat
            ga1 = g1 if d == 1.0 else 1.0 - g1
            ga2_hat = g2_hat if d == 1.0 else 1.0 - g2_hat
            ga2 = g2 if d == 1.0 else 1.0 - g2
            big1_hat, big1 = ga1_hat * c1_hat, ga1 * c1
            big2_hat, big2 = big1_hat * ga2_hat * c2_hat, big1 * ga2 * c2
            out[f"{label}_mech_err_n1"] = _rmse((big1_hat - big1) / big1_hat, 0.0)
            out[f"{label}_mech_err_n2"] = _rmse(((big2_hat - big2) / big2_hat)[at2], 0.0)
            q2_true = _long_q2(w1, w2, l2f, d, d)
            q1_true = long_q1(w1, w2, np.full_like(w1, d), int(d))
            out[f"{label}_rmse_q1"] = _rmse(np.asarray(s1.initial, dtype=float), q1_true)
            out[f"{label}_rmse_q2"] = _rmse(np.asarray(s2.initial, dtype=float)[at2], q2_true[at2])
    return out


def finite_shares(est: str, result: Any, frame: pd.DataFrame) -> dict[str, float]:
    """Correctly specified arm on the finite law: the share of *read* predictions whose
    design cell is empty in the training fold (``CellMeans`` then predicts the training mean),
    per nuisance and pooled, from the fold assignment and the data alone; and the share of
    scored rows whose cumulative factor ``g_bounds`` truncated, per regimen and node."""
    folds = np.asarray(result.folds.assignment)
    w, a1, c1, l2, a2, c2 = (
        np.nan_to_num(frame[c].to_numpy(float), nan=-1.0)
        for c in ("W", "A1", "C1", "L2", "A2", "C2")
    )
    at1 = c1 == 1.0
    observed_y = at1 & (c2 == 1.0)
    regs = ["natural", "double"] if est == "ipsi" else ["never", "always"]
    arms: list[float | None] = [None] if est == "ipsi" else [0.0, 1.0]

    reads: dict[str, list[int]] = {}

    def count(
        name: str, train_rows: Any, train_cells: Any, read_rows: Any, read_cells: Any
    ) -> None:
        total = reads.setdefault(name, [0, 0])
        for f in np.unique(folds):
            held = (folds == f) & read_rows
            if not held.any():
                continue
            train = (folds != f) & train_rows
            seen = {tuple(row) for row in np.asarray(train_cells)[train]}
            cells = np.asarray(read_cells)[held]
            total[0] += int(sum(tuple(row) not in seen for row in cells))
            total[1] += int(len(cells))

    ones = np.ones_like(w, dtype=bool)
    count("g1", ones, np.column_stack([w]), ones, np.column_stack([w]))
    count("c1", ones, np.column_stack([w, a1]), ones, np.column_stack([w, a1]))
    count("g2", at1, np.column_stack([w, a1, l2]), at1, np.column_stack([w, a1, l2]))
    count("c2", at1, np.column_stack([w, a1, l2, a2]), at1, np.column_stack([w, a1, l2, a2]))
    q2_train = np.column_stack([w, a1, l2, a2])
    q1_train = np.column_stack([w, a1])
    for d in arms:
        if d is None:
            for arm_value in (0.0, 1.0):
                cells2 = np.column_stack([w, a1, l2, np.full_like(w, arm_value)])
                count("q2", observed_y, q2_train, at1, cells2)
                count("q1", at1, q1_train, ones, np.column_stack([w, np.full_like(w, arm_value)]))
        else:
            follow = at1 & (a1 == d)
            cells2 = np.column_stack([w, a1, l2, np.full_like(w, d)])
            count("q2", observed_y, q2_train, follow, cells2)
            count("q1", at1, q1_train, ones, np.column_stack([w, np.full_like(w, d)]))
    out: dict[str, float] = {}
    empty = total = 0
    for name, (e, t) in reads.items():
        out[f"empty_share_{name}"] = e / t if t else float("nan")
        empty += e
        total += t
    out["empty_share_all"] = empty / total if total else float("nan")
    for label in regs:
        fit = result.fits[label]
        bounded = np.asarray(fit.cumulative, dtype=float)
        raw = np.asarray(fit.cumulative_unbounded, dtype=float)
        for s in fit.steps:
            rows = np.asarray(s.at_risk, dtype=bool)
            col = s.time - 1
            moved = ~np.isclose(bounded[rows, col], raw[rows, col], rtol=1e-12, atol=0.0)
            out[f"trunc_share_{label}_n{s.time}"] = float(moved.mean()) if rows.any() else 0.0
        out[f"trimmed_share_{label}"] = float(np.nan_to_num(getattr(fit, "trimmed_share", 0.0)))
    return out


# ---------------------------------------------------------------------------------- blip


def draw_blip(arm: str, seed: int) -> pd.DataFrame:
    from tests.studies import blip_projection_laws as laws

    return laws.draw("P" if arm == "cs" else "N", N, seed)


def blip_truths(arm: str) -> dict[str, float]:
    from tests.studies import blip_projection_laws as laws

    return {k: float(v) for k, v in laws.truths("P" if arm == "cs" else "N").items()}


def fit_blip(arm: str, frame: pd.DataFrame, k: int, seed: int) -> Any:
    from cleverly.longitudinal import BlipProjection
    from tests.studies import blip_projection as bp

    law = "P" if arm == "cs" else "N"
    columns = bp._columns(law)
    features = bp._features(law)
    nodes = sorted(features)
    learners = bp.LEARNERS["saturated" if arm == "cs" else "learned"]()
    return BlipProjection(
        nodes,
        features=features,
        weights=bp._weights(law),
        weights_kind="known",
        n_folds=k,
        simultaneous=False,
        random_state=seed,
        **learners,
    ).fit(frame, **columns)


# ----------------------------------------------------------------------------- one draw


def truths_of(cell: str) -> dict[str, float]:
    est, arm = cell.split(":")
    if est == "blip":
        return blip_truths(arm)
    if est == "tmle":
        return {}
    return finite_truths(est) if arm == "cs" else long_truths(est)


def _realized_folds(result: Any) -> int | None:
    if hasattr(result, "single"):
        result = result.single()
    plan = getattr(result, "split_plan", None)
    if plan is not None:
        return int(plan.n_folds)
    folds = getattr(result, "folds", None)
    if folds is not None and hasattr(folds, "n_folds"):
        return int(folds.n_folds)
    return None


def _rows(frame_out: pd.DataFrame, truth: dict[str, float]) -> list[dict[str, Any]]:
    rows = []
    for _, rec in frame_out.iterrows():
        name = str(rec["estimand"])
        if name not in truth:
            continue

        def get(col: str) -> Any:
            value = rec.get(col, None)
            if value is None:
                return None
            try:
                value = float(value)
            except (TypeError, ValueError):
                return str(value)
            return value if np.isfinite(value) else None

        rows.append(
            {
                "estimand": name,
                "truth": float(truth[name]),
                "psi": get("psi"),
                "se": get("std_err"),
                "lo": get("ci_lower"),
                "hi": get("ci_upper"),
                "df": get("effective_df"),
                "support": str(rec.get("support", "")),
                "inference": str(rec.get("inference", "influence_curve") or "influence_curve"),
                "plugin_se": get("plugin_std_err"),
            }
        )
    return rows


def run_draw(cell: str, draw: int, smoke: bool = False) -> dict[str, Any]:
    est, arm = cell.split(":")
    seed = data_seed(cell, draw, smoke)
    if est == "tmle":
        frame, truth = draw_point(arm, seed)
    elif est == "blip":
        frame, truth = draw_blip(arm, seed), blip_truths(arm)
    else:
        frame = draw_finite(seed) if arm == "cs" else draw_long(seed)
        truth = truths_of(cell)
    fits = list(FITS)
    if est != "blip" and draw < R11_DRAWS:
        fits.append(R11_FIT)
    record: dict[str, Any] = {
        "cell": cell,
        "estimator": est,
        "arm": arm,
        "draw": draw,
        "data_seed": seed,
        "n": int(len(frame)),
        "smoke": smoke,
        "fits": [],
    }
    for name, k, split, repeats in fits:
        fseed = fit_seed(cell, draw, k, split, repeats, smoke)
        entry: dict[str, Any] = {
            "fit": name,
            "K": k,
            "split": split,
            "repeats": repeats,
            "fit_seed": fseed,
        }
        start = time.perf_counter()
        cpu = time.process_time()
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                if est == "tmle":
                    result = fit_point(arm, frame, k, repeats, fseed)
                elif est == "blip":
                    result = fit_blip(arm, frame, k, fseed)
                else:
                    result = fit_sequential(est, arm, frame, k, repeats, fseed)
            entry["seconds"] = time.perf_counter() - start
            entry["cpu_seconds"] = time.process_time() - cpu
            entry["warnings"] = len(caught)
            entry["warning_kinds"] = sorted({type(w.message).__name__ for w in caught})
            entry["realized_folds"] = _realized_folds(result)
            entry["rows"] = _rows(result.to_frame(), truth)
            if split == 0 and repeats == 1:
                try:
                    if est == "tmle":
                        entry["nuisance"] = point_nuisance(arm, result, frame)
                    elif est == "blip":
                        if arm == "ad":
                            from tests.studies import blip_projection as bp

                            entry["nuisance"] = bp.nuisance_errors(result, frame)
                    elif arm == "ad":
                        entry["nuisance"] = sequential_nuisance(est, result, frame)
                    else:
                        entry["shares"] = finite_shares(est, result, frame)
                except Exception as exc:  # a reading failure never costs the fit
                    entry["nuisance_error"] = f"{type(exc).__name__}: {exc}"[:500]
            elif est in ("ltmle", "sdr", "ipsi") and arm == "cs" and repeats == 1:
                try:
                    entry["shares"] = finite_shares(est, result, frame)
                except Exception as exc:
                    entry["nuisance_error"] = f"{type(exc).__name__}: {exc}"[:500]
        except Exception as exc:
            entry["seconds"] = time.perf_counter() - start
            entry["cpu_seconds"] = time.process_time() - cpu
            entry["error"] = f"{type(exc).__name__}: {exc}"[:1000]
            entry["traceback"] = traceback.format_exc()[-2000:]
        record["fits"].append(entry)
    return record


# --------------------------------------------------------------------------------- runner


def _task(args: tuple[str, int, bool, str]) -> tuple[str, int, float]:
    cell, draw, smoke, output = args
    target = Path(output) / "records" / cell.replace(":", "_") / f"{draw:04d}.json"
    if target.exists():
        return cell, draw, 0.0
    start = time.perf_counter()
    record = run_draw(cell, draw, smoke)
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".json.partial")
    partial.write_text(json.dumps(record, default=_json_default))
    os.replace(partial, target)
    return cell, draw, time.perf_counter() - start


def _json_default(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    return str(value)


def tasks(cells: list[str], draws: int, shard: tuple[int, int]) -> list[tuple[str, int]]:
    index, total = shard
    ordered = [(c, d) for c in cells for d in range(draws)]
    mine = [t for position, t in enumerate(ordered) if position % total == index - 1]
    # Heaviest cells first, so the pool's tail is the cheap finite-law draws.
    return sorted(mine, key=lambda t: (-COST[t[0]], t[1]))


def _environment() -> dict[str, Any]:
    import cleverly
    import scipy
    import sklearn

    root = Path(cleverly.__file__).resolve().parents[2]
    try:
        head = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True
        ).stdout.strip()
    except OSError:
        head, dirty = "", "unknown"
    return {
        "cleverly_commit": head,
        "cleverly_tree_clean": dirty == "",
        "cleverly_file": cleverly.__file__,
        "versions": {
            "python": platform.python_version(),
            "cleverly": cleverly.__version__,
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__,
            "pandas": pd.__version__,
        },
        "nproc": os.cpu_count(),
        "threads": {
            k: os.environ.get(k)
            for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
        },
    }


def cmd_run(args: argparse.Namespace) -> None:
    cells = list(CELLS) if args.cells == "all" else args.cells.split(",")
    for cell in cells:
        if cell not in CELLS:
            raise SystemExit(f"unknown cell {cell!r}; cells are {', '.join(CELLS)}")
    shard = tuple(int(x) for x in args.shard.split("/"))
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    config = {
        "plan": "rows/X310/plan.md rev 5, section 5.1",
        "seed": SEED,
        "n": N,
        "draws": args.draws,
        "cells": cells,
        "shard": args.shard,
        "smoke": args.smoke,
        "fits": [list(f) for f in FITS],
        "r11": {"fit": list(R11_FIT), "draws": R11_DRAWS},
        "environment": _environment(),
    }
    run_json = out / "run.json"
    if run_json.exists():
        old = json.loads(run_json.read_text())
        keep = ("seed", "n", "draws", "cells", "shard", "smoke", "fits")
        if any(old.get(k) != config.get(k) for k in keep) or (
            old["environment"]["cleverly_commit"] != config["environment"]["cleverly_commit"]
        ):
            raise SystemExit(
                "run.json in the output was written by a different configuration or commit; "
                "relaunch with the same command at the same pin, or use a fresh --output"
            )
    else:
        run_json.write_text(json.dumps(config, indent=2))
    todo = tasks(cells, args.draws, shard)  # type: ignore[arg-type]
    present = sum(
        (out / "records" / c.replace(":", "_") / f"{d:04d}.json").exists() for c, d in todo
    )
    print(f"tasks {len(todo)}, present {present}, jobs {args.jobs}", flush=True)
    work = [(c, d, args.smoke, str(out)) for c, d in todo]
    done = present
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = [pool.submit(_task, w) for w in work]
        for future in as_completed(futures):
            cell, draw, seconds = future.result()
            if seconds > 0:
                done += 1
                print(
                    f"{time.strftime('%H:%M:%S')} {cell} draw {draw} {seconds:.1f}s "
                    f"[{done}/{len(todo)}]",
                    flush=True,
                )
    missing = [
        (c, d)
        for c, d in todo
        if not (out / "records" / c.replace(":", "_") / f"{d:04d}.json").exists()
    ]
    if missing:
        raise SystemExit(f"{len(missing)} tasks missing after the pool finished")
    (out / "done.json").write_text(
        json.dumps(
            {"tasks": len(todo), "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        )
    )
    print("done", flush=True)


def cmd_truths(args: argparse.Namespace) -> None:
    from cleverly.datasets import make_longitudinal

    _, published = make_longitudinal(10, seed=0)
    checks = {
        "always (GH) vs make_longitudinal": (long_truth(1), published["ey_regimen[always]"]),
        "never (GH) vs make_longitudinal": (long_truth(0), published["ey_regimen[never]"]),
        "natural course (GH, tilt 1) vs static mixture by MC": None,
    }
    # Natural course under no censoring by Monte Carlo, 2e6 units, as a check of the tilt path.
    rng = np.random.default_rng(1)
    m = 2_000_000
    w1, w2 = rng.standard_normal(m), rng.standard_normal(m)
    out_mc = {}
    for delta in (1.0, DELTA):
        rng2 = np.random.default_rng(2)
        u1, e, u2 = (rng2.random(m), rng2.standard_normal(m), rng2.random(m))
        a1 = (u1 < _tilt(long_g1(w1, w2), delta)).astype(float)
        l2 = _long_l2_mean(w1, a1) + e
        a2 = (u2 < _tilt(long_g2(w2, a1, l2), delta)).astype(float)
        p = _long_q2(w1, w2, l2, a1, a2)
        out_mc[delta] = (float(p.mean()), float(p.std() / np.sqrt(m)))
    checks["natural course (GH, tilt 1) vs static mixture by MC"] = (
        long_truth(("tilt", 1.0)),
        out_mc[1.0][0],
    )
    checks["double tilt (GH) vs MC"] = (long_truth(("tilt", DELTA)), out_mc[DELTA][0])
    for name, (a, b) in checks.items():
        print(f"{name}: {a:.10f} {b:.10f} diff {a - b:+.2e}")
    print("MC SE", {k: v[1] for k, v in out_mc.items()})
    for cell in CELLS:
        if not cell.startswith("tmle"):
            print(cell, truths_of(cell))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("--output", required=True)
    run.add_argument("--shard", default="1/1")
    run.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    run.add_argument("--draws", type=int, default=DRAWS)
    run.add_argument("--cells", default="all")
    run.add_argument("--smoke", action="store_true", help="the smoke's own seed streams")
    run.set_defaults(func=cmd_run)
    truths = sub.add_parser("truths")
    truths.set_defaults(func=cmd_truths)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
