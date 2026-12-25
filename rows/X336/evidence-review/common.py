"""Helpers shared by the probes: sampling units in pairs, designs and fits."""

from __future__ import annotations

import copy
import warnings
from collections.abc import Callable
from dataclasses import replace
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly import ReplicateDesign
from cleverly._inference_status import REPLICATE_DF_FLOOR
from cleverly.bases import Linear, Modifiers, UserBasis
from cleverly.data import CausalData
from cleverly.effect_modification import EffectModification
from cleverly.estimators import DRTMLE, TMLE
from cleverly.inference import cluster_jackknife
from cleverly.inference.influence import make_estimate
from cleverly.inference.replicate import (
    replicate_centring_warning,
    replicate_variance,
    with_linearized,
)
from cleverly.interventions import Incremental
from cleverly.longitudinal import IPSI, LTMLE, SDR, BlipProjection, LongitudinalData
from cleverly.longitudinal import estimator as longitudinal_module
from cleverly.msm import MSM
from tests.unit.test_replicate_weights import _brr, _jk1, _jkn

PAIRS = 20
PER = 10
THIN = (0, 3, 6, 9, 12, 15, 18, 21)
FEW = "few_deciding_units_plugin"


def units(thin: tuple[int, ...] = THIN, *, per: Any = PER, seed: int = 0) -> pd.DataFrame:
    """Sampling units of ``per`` rows in pairs, with ``V`` 1 in the units ``thin`` alone."""
    rng = np.random.default_rng(seed)
    psu = np.repeat(np.arange(2 * PAIRS), per)
    n = psu.size
    w, x = rng.normal(size=n), rng.uniform(-1.0, 1.0, n)
    v = np.isin(psu, thin).astype(float)
    a = rng.permutation(np.arange(n) % 2).astype(float)
    y = 0.4 * w + 0.3 * v + a * (0.5 + 0.4 * v + 0.6 * x + 0.5 * w) + rng.normal(size=n)
    return pd.DataFrame(
        {"Y": y, "A": a, "V": v, "X": x, "W": w, "psu": psu, "st": psu // 2, "wt": 1.0}
    )


def design(
    frame: pd.DataFrame, kind: str = "JKn", **settings: Any
) -> tuple[pd.DataFrame, ReplicateDesign]:
    """The frame with the replicate columns of ``kind``."""
    psu, stratum = frame["psu"].to_numpy(), frame["st"].to_numpy()
    multipliers = {
        "JK1": lambda: _jk1(psu),
        "JKn": lambda: _jkn(psu, stratum),
        "BRR": lambda: _brr(psu, stratum, PAIRS),
    }[kind]()
    names = tuple(f"r{j}" for j in range(multipliers.shape[1]))
    columns = pd.DataFrame(multipliers * frame["wt"].to_numpy()[:, None], columns=list(names))
    if kind != "JK1":
        settings.setdefault("strata", "st")
    return pd.concat([frame, columns], axis=1), ReplicateDesign(names, kind, **settings)


def quiet(call: Callable[[], Any]) -> Any:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return call()


def point(frame: pd.DataFrame, rep: Any = None, **settings: Any) -> Any:
    """A fit of the projection on ``terms``, or of a working model with ``msm=``."""
    terms = settings.pop("terms", ("V", "X"))
    estimator = settings.pop("estimator", TMLE)
    options: dict[str, Any] = {
        "outcome_learner": LinearRegression(),
        "treatment_learner": LogisticRegression(),
        "cross_fit": False,
        "q_bounds": (-12.0, 14.0),
        "random_state": 0,
        "simultaneous": False,
    }
    if "msm" not in settings:
        options["effect_modification"] = EffectModification(
            Linear(list(terms)), Modifiers(list(terms)), "difference"
        )
    known = settings.pop("treatment_probabilities", None)
    frame = frame.assign(p=0.5)
    columns: dict[str, Any] = {} if rep is None else {"replicates": rep}
    if rep is None or rep.type == "other":
        columns["id"] = "psu"
    data = CausalData.from_frame(
        frame,
        outcome="Y",
        treatment="A",
        covariates=["W", *(c for c in ("V", "X", "Z") if c in frame)],
        weights="wt",
        treatment_probabilities=known,
        **columns,
    )
    return quiet(lambda: estimator(**(options | settings)).fit(data).single())


def named(result: Any, end: str) -> Any:
    """The estimate whose name ends in ``[end]``."""
    (found,) = [e for name, e in result.estimates.items() if name.endswith(f"[{end}]")]
    return found


def describe(e: Any) -> str:
    """Value, standard error, reference, interval and status, also of a withheld estimate."""
    se = float(np.sqrt(e.variance))
    out = f"{e.psi:+.4g} se {se:.4g}"
    if e.supplies_inference:
        df = "z" if e.reference_df is None else f"{e.reference_df:.1f}"
        out += f" df {df} ci ({e.ci[0]:.4g}, {e.ci[1]:.4g})"
    else:
        out += " WITHHELD"
    return out + f" {e.inference}"
