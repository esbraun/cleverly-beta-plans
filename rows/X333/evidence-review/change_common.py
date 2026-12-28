"""Fixtures of tests/unit/test_projection_fold_rank.py at f7f3e0af. Run a change_*.py with this folder and the src of a checkout on PYTHONPATH."""
from typing import Any
import numpy as np, pandas as pd, warnings
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import effect_curves
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.estimators import CTMLE, DRTMLE, TMLE, targeting
from cleverly.inference import BootstrapResult, run_bootstrap
from cleverly.inference.bootstrap import bootstrap_band
from cleverly.learners.crossfit import random_partition
from cleverly.msm import MSM

N = 300
CODINGS = ((0.0, 1.0), (1.0, 0.0), (37.2, 41.9))
FOLDS = [test for _, test in random_partition(N, 5, seed=0)]
TERMS = ("one", "a", "V", "a:V")


def _interaction(arm: Any, data: Any) -> np.ndarray:
    v = np.asarray(data["V"], dtype=float)
    a = np.full(v.size, float(arm)) if np.ndim(arm) == 0 else np.asarray(arm, dtype=float)
    return np.column_stack([np.ones(v.size), a, v, a * v])


def _additive(arm: Any, data: Any) -> np.ndarray:
    return _interaction(arm, data)[:, :3]


def msm(link: str = "identity", *, additive: bool = False, **settings: Any) -> dict[str, Any]:
    design, terms = (_additive, TERMS[:3]) if additive else (_interaction, TERMS)
    return {"msm": MSM(design=design, terms=terms, link=link, design_kind="known", **settings)}


def contrast(scale: str = "difference", **pair: Any) -> dict[str, Any]:
    return {
        "effect_modification": EffectModification(Linear(["V"]), Modifiers(["V"]), scale, **pair)
    }


def frame(rare: Any, *, treated: Any = None, arms: int = 2, seed: int = 0) -> pd.DataFrame:
    """``N`` rows with ``V = 1`` on the rows ``rare``, whose arms are ``treated`` when given."""
    rng = np.random.default_rng(seed)
    a = rng.integers(0, arms, N).astype(float)
    v = np.zeros(N)
    v[rare] = 1.0
    if treated is not None:
        a[rare] = treated
    w = rng.normal(size=N)
    y = 5.0 + 0.5 * w + (a == 1) * (1.0 + v) + 0.5 * v + rng.normal(size=N)
    return pd.DataFrame({"Y": y, "A": a, "V": v, "W": w})


def coded(data: pd.DataFrame, coding: tuple[float, float]) -> pd.DataFrame:
    low, high = coding
    return data.assign(V=low + (high - low) * data["V"])


def fit(data: pd.DataFrame, estimator: Any = TMLE, columns: Any = None, **settings: Any) -> Any:
    options: dict[str, Any] = {
        "outcome_learner": LinearRegression(),
        "treatment_learner": DummyClassifier(),
        "n_folds": 5,
        "random_state": 0,
        "simultaneous": False,
        "q_bounds": (0.0, 20.0),
    }
    covariates = [name for name in ("V", "W", "S") if name in data]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return estimator(**(options | settings)).fit(
            data, outcome="Y", treatment="A", covariates=covariates, **(columns or {})
        )


def slope(result: Any, coding: tuple[float, float]) -> float:
    """The last coefficient, which a recoding of ``V`` only rescales, per unit of the feature."""
    return float(list(result.estimates.values())[-1].psi) * (coding[1] - coding[0])


