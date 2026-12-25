"""Score assessments for the probes."""
from __future__ import annotations
import warnings
from typing import Any
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment, ReplicateDesign
from cleverly.bases import Modifiers
from tests.unit.test_replicate_weights import _jk1
RISK = "risk_difference"
DECLARED = ("cluster", "weights", "replicates", "missingness")
def frame(
    s: np.ndarray, *, binary: bool = True, seed: int = 0, z: np.ndarray | None = None
) -> pd.DataFrame:
    """A randomized draw with the score ``s``, which modifies the effect."""
    rng = np.random.default_rng(seed)
    n = s.size
    w, a = rng.uniform(-1.0, 1.0, n), rng.permutation(np.arange(n) % 2)
    mean = -0.4 + 0.6 * w + a * (0.3 + 0.8 * s)
    y = rng.binomial(1, expit(mean)) if binary else 2.0 + mean + rng.normal(size=n)
    out = pd.DataFrame({"Y": y, "A": a, "W": w, "S": s, "psu": np.arange(n) % 40, "wt": 1.0})
    return out if z is None else out.assign(Z=z)


def assess(data: pd.DataFrame, scale: str = "difference", **settings: Any) -> Any:
    declared = {k: settings.pop(k) for k in DECLARED if k in settings}
    study = CausalStudy(
        data,
        design=PointTreatment(outcome="Y", treatment="A", adjustment=("W", "S"), **declared),
    )
    if "Z" in data:
        settings |= {"compare": "Z", "compare_computed_from": ["W"]}
    binary = set(np.unique(data["Y"].dropna())) <= {0, 1}
    options: dict[str, Any] = {
        "computed_from": ["S"],
        "score_kind": "external",
        "scale": scale,
        "outcome_learner": LogisticRegression() if binary else LinearRegression(),
        "treatment_learner": LogisticRegression(),
        "cross_fit": False,
        "random_state": 0,
    }
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return study.identify(ConditionalContrast(Modifiers(["S"]))).assess_score(
            "S", **(options | settings)
        )


def pattern(n: int, *values: float) -> np.ndarray:
    return np.asarray(values)[np.arange(n) // 2 % len(values)]
