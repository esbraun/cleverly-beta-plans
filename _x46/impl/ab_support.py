"""Fixtures of ``tests/unit/test_longitudinal_repeats.py``: fits, samples and golden summaries.

Every fit estimates every nuisance with saturated cell means (:class:`CellMeans`), so a draw
differs from another draw only through its fold assignment.  The golden record of
``repeats=1`` in :mod:`tests.unit._longitudinal_repeats_golden` was written by
:func:`golden_records` before the repeated-draw refactor changed any source file.
"""

from __future__ import annotations

import warnings
from collections.abc import Callable
from typing import Any

import numpy as np
import pandas as pd

import tests.discrete_law_longitudinal as law
import tests.discrete_law_longitudinal_incremental as incremental
from cleverly.longitudinal import IPSI, LTMLE, SDR, DynamicRegimen
from cleverly.msm import MSM
from tests.discrete_law_longitudinal import CellMeans
from tests.studies.ltmle_crossfit_properties import sample
from tests.unit.test_long_panel import build as build_long_panel
from tests.unit.test_long_panel import long_panel

#: The static and dynamic plans of law D, reference ``never``.
REGIMENS: dict[str, Any] = {
    "never": 0,
    "always": 1,
    "treat_if_l2": DynamicRegimen(
        "treat_if_l2", (0, lambda history: history["L2"]), rule_kind="known"
    ),
}
REFERENCE = "never"
COLUMNS: dict[str, Any] = {
    "outcome": "Y",
    "treatment": ["A1", "A2"],
    "baseline": ["W"],
    "time_varying": [[], ["L2"]],
    "censoring": ["C1", "C2"],
}
#: The shipped default.  No true node probability of law D is below 0.25, so it never binds
#: at the truth, and a training cell with no treated row cannot put a weight of 1e8 on a row.
G_BOUNDS = (0.01, 1.0)
#: The working model of the MSM fixture: an intercept and a duration of treatment.
DURATION = {"never": 0.0, "always": 2.0, "treat_if_l2": 1.0}
#: The sample size and seed of the shared law-D frame.
N = 2_000
SEED = 4_601


def frame(n: int = N, seed: int = SEED) -> pd.DataFrame:
    """A sample of law D."""
    return sample(law.PROBS, n, seed)


def cells() -> dict[str, Any]:
    """Saturated cell means in every learner slot."""
    return {
        "outcome_learner": CellMeans(),
        "pseudo_learner": CellMeans(),
        "treatment_learner": CellMeans(),
        "censoring_learner": CellMeans(),
    }


def _settings(overrides: dict[str, Any]) -> dict[str, Any]:
    settings: dict[str, Any] = {
        **cells(),
        "n_folds": 5,
        "learner_folds": 2,
        "g_bounds": G_BOUNDS,
        "random_state": 11,
    }
    settings.update(overrides)
    if settings.get("repeats", 1) == 1:
        settings.pop("repeats", None)
    return settings


def ltmle(rows: pd.DataFrame, **overrides: Any) -> Any:
    """``LTMLE`` of the three law-D plans."""
    return LTMLE(REGIMENS, reference=REFERENCE, **_settings(overrides)).fit(rows, **COLUMNS)


def sdr(rows: pd.DataFrame, **overrides: Any) -> Any:
    """``SDR`` of the three law-D plans."""
    return SDR(REGIMENS, reference=REFERENCE, **_settings(overrides)).fit(rows, **COLUMNS)


def msm_model() -> MSM:
    """An intercept and a duration term over the three law-D plans, unit weights."""

    def design(label: Any, horizon: int, rows: Any) -> np.ndarray:
        del horizon
        return np.column_stack(
            [np.ones(len(rows)), np.full(len(rows), float(DURATION[str(label)]))]
        )

    def weight(label: Any, horizon: int, rows: Any) -> np.ndarray:
        del label, horizon
        return np.ones(len(rows))

    return MSM(
        design=design,
        terms=("(intercept)", "duration"),
        weights=weight,
        weights_kind="known",
        design_kind="known",
    )


def msm(rows: pd.DataFrame, **overrides: Any) -> Any:
    """``LTMLE`` with the two-term working model over the law-D plans."""
    return LTMLE(REGIMENS, msm=msm_model(), **_settings(overrides)).fit(rows, **COLUMNS)


#: The incremental plans: the natural course is the reference.
TILTS = incremental.DELTAS


def ipsi_frame(n: int = N, seed: int = SEED) -> pd.DataFrame:
    """A sample of the censored incremental law ``C``."""
    return incremental.sample(incremental.LAW_C, n, seed)


def ipsi(rows: pd.DataFrame, **overrides: Any) -> Any:
    """``IPSI`` of three constant tilts on law ``C``."""
    from tests.studies.longitudinal_incremental_common import Q_BOUNDS, constant_plans, regimens

    settings = _settings(overrides)
    settings.setdefault("q_bounds", Q_BOUNDS)
    return IPSI(
        regimens(constant_plans(TILTS)), reference=incremental.REFERENCE, **settings
    ).fit(rows, **incremental.columns(incremental.LAW_C))


def survival_frame(n: int = N, seed: int = SEED) -> pd.DataFrame:
    """A sample of the three-node survival law ``D`` of the incremental oracle."""
    return incremental.sample(incremental.LAW_D, n, seed)


def survival(rows: pd.DataFrame, **overrides: Any) -> Any:
    """``LTMLE`` of always and never at horizons 1 to 3 on the survival law."""
    return LTMLE(
        {"never": 0, "always": 1},
        reference="never",
        horizons=[1, 2, 3],
        **_settings(overrides),
    ).fit(rows, **incremental.columns(incremental.LAW_D))


def clustered_frame(n: int = N, seed: int = SEED) -> pd.DataFrame:
    """A sample of the clustered law, in clusters of ten."""
    return incremental.sample_clustered(n, 10, seed)


def clustered(rows: pd.DataFrame, **overrides: Any) -> Any:
    """``LTMLE`` of always and never on the clustered law, grouped by ``id``."""
    from tests.studies.longitudinal_incremental_common import Q_BOUNDS

    target = incremental.LAW_CK.halves[0]
    settings = _settings(overrides)
    settings.setdefault("q_bounds", Q_BOUNDS)
    return LTMLE({"never": 0, "always": 1}, reference="never", **settings).fit(
        rows, id="id", **incremental.columns(target)
    )


def panel_frame() -> pd.DataFrame:
    """The long panel of ``tests/unit/test_long_panel.py``."""
    return long_panel(n=600, seed=2)


def panel(rows: pd.DataFrame, **overrides: Any) -> Any:
    """``LTMLE`` of an always-offer and a never-offer plan on the long panel.

    The panel's covariates are continuous, so the learners are logistic and linear
    regressions rather than cell means.
    """
    from sklearn.linear_model import LinearRegression, LogisticRegression

    settings = _settings(overrides)
    settings.update(
        outcome_learner=LogisticRegression(max_iter=1000),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
        n_folds=overrides.get("n_folds", 2),
    )
    return LTMLE(
        {"never": ("none",) * 3, "always": ("offer",) * 3}, reference="never", **settings
    ).fit(build_long_panel(rows))


#: Each golden fit: the sample it reads and the fit.
GOLDEN: dict[str, tuple[Callable[[], pd.DataFrame], Callable[..., Any]]] = {
    "ltmle": (frame, ltmle),
    "sdr": (frame, sdr),
    "ipsi": (ipsi_frame, ipsi),
    "msm": (frame, msm),
    "survival": (survival_frame, survival),
    "clustered": (clustered_frame, clustered),
    "panel": (panel_frame, panel),
}


def fit_recording(name: str, **overrides: Any) -> tuple[Any, list[str]]:
    """One golden fit and the text of every warning it raised."""
    rows_of, build = GOLDEN[name]
    rows = rows_of()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = build(rows, **overrides)
    texts = [f"{item.category.__name__}: {item.message}" for item in caught]
    return result, texts


def numbers(result: Any) -> dict[str, float]:
    """The floats a golden record pins: each estimate and two projections of its curve."""
    probe = np.random.default_rng(0).normal(size=result.data.n)
    out: dict[str, float] = {}
    for name, estimate in result.estimates.items():
        curve = np.asarray(estimate.influence_curve, dtype=float)
        out[f"{name}|psi"] = float(estimate.psi)
        out[f"{name}|se"] = float(estimate.plugin_std_error)
        out[f"{name}|square"] = float(np.mean(curve**2))
        out[f"{name}|probe"] = float(curve @ probe)
    if result.simultaneous is not None:
        out["band|critical"] = float(result.simultaneous.critical_value)
    return out


def texts(result: Any, warned: list[str]) -> dict[str, Any]:
    """The text a golden record pins: digests, warnings, settings and score rows."""
    contrast = any(estimate.scale != "level" for estimate in result.estimates.values())
    record: dict[str, Any] = {
        "fold_fingerprint": result.provenance.fold_fingerprint,
        "warnings": sorted(warned),
        "describe": list(result.config.describe(contrast=contrast)),
    }
    if result.config.estimator == "tmle":
        frame_ = result.diagnostics.score_equations().to_frame()
        record["score_rows"] = [
            "|".join(str(frame_[column].iloc[row]) for column in ("regimen", "horizon", "time"))
            for row in range(len(frame_))
        ]
    return record


def golden_records() -> dict[str, dict[str, Any]]:
    """The golden record of every fixture fit at ``repeats=1``."""
    out: dict[str, dict[str, Any]] = {}
    for name in GOLDEN:
        result, warned = fit_recording(name)
        out[name] = {"numbers": numbers(result), "texts": texts(result, warned)}
    return out
