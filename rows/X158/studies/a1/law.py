"""X158 A1: the laws, the oracle learners and the declared cells (A1-plan.md Rev 9).

The oracle outcome regression and the near-oracle hazards are copied from
``probes/a1-review2/oracle_fit_lib.py`` (``Qf``, ``OracleQ``, ``OracleHazard``), with the
treatment mean's ``W1`` coefficient ``b`` made a parameter (the review-2 class hardcodes 0.6;
the dial uses 0.45).  The contrast law's oracles are review 4's (``r4/c4.py``) on the registered
``tests/studies/dose_response_law.py``.

The closed-form densities the oracle density check compares against live in ``truths.py`` and
share no code with these hazards.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.base import BaseEstimator, ClassifierMixin

TMLE_ROOT = "/home/user/cleverly-tmle"
if TMLE_ROOT not in sys.path:
    sys.path.insert(0, TMLE_ROOT)

from cleverly.dose_response import DoseResponse  # noqa: E402
from tests.studies import dose_response_law as L  # noqa: E402

PINNED_COMMIT = "192fddd6"

ALARM_SUPPORT = (0.5, 4.5)
TWIN_SUPPORT = (0.5, 5.5)
ALARM_DOSES = (2.5, 3.5, 4.0, 4.25)
ALARM_BANDWIDTHS = (0.8, 1.2)
CONTRAST_DOSES = (0.1, 0.25, 0.5, 4.5, 4.75, 4.9)
CONTRAST_BANDWIDTHS = (0.4, 0.5, 1.0)
CONTRAST_SUPPORT = (0.0, 5.0)
ALARM_B = 0.6
DIAL_B = 0.45


def alarm_curve(support: tuple[float, float]) -> DoseResponse:
    return DoseResponse(doses=ALARM_DOSES, bandwidths=ALARM_BANDWIDTHS, support=support)


def contrast_curve() -> DoseResponse:
    return DoseResponse(
        doses=CONTRAST_DOSES, bandwidths=CONTRAST_BANDWIDTHS, support=CONTRAST_SUPPORT
    )


# ------------------------------------------------------------------------- alarm law


def Qf(a, w1, w2):
    """The alarm law's outcome regression (``common.py:law``)."""
    return 1 / (1 + np.exp(-(-0.5 + 0.6 * np.sin(a) + 0.5 * w1 - 0.4 * w2)))


def alarm_sample(n: int, seed: int, b: float = ALARM_B) -> pd.DataFrame:
    """``common.py:law`` without the clip, with the treatment mean's ``W1`` coefficient ``b``."""
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n)
    w2 = rng.binomial(1, 0.4, n).astype(float)
    a = 2.5 + b * w1 - 0.5 * w2 + rng.normal(size=n)
    y = rng.binomial(1, Qf(a, w1, w2)).astype(float)
    return pd.DataFrame(dict(W1=w1, W2=w2, A=a, Y=y))


class OracleQ(ClassifierMixin, BaseEstimator):
    """The alarm law's true ``Q`` (design columns ``A, W1, W2``)."""

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X)
        p = Qf(X[:, 0], X[:, 1], X[:, 2])
        return np.column_stack([1 - p, p])


class OracleHazard(ClassifierMixin, BaseEstimator):
    """True bin hazards on the fit's own edges (design columns ``W1, W2, bin``), mean ``2.5 + b W1 - 0.5 W2``."""

    def __init__(self, edges=None, b=ALARM_B):
        self.edges = edges
        self.b = b

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X)
        e = np.asarray(self.edges)
        k = X[:, 2].astype(int)
        m = 2.5 + self.b * X[:, 0] - 0.5 * X[:, 1]
        lo = np.where(k == 0, -np.inf, e[k])
        hi = e[k + 1]
        lam = -np.expm1(norm.logsf(hi - m) - norm.logsf(lo - m))
        return np.column_stack([1 - lam, lam])


# ---------------------------------------------------------------------- contrast law


def contrast_sample(n: int, seed: int) -> pd.DataFrame:
    """The registered sampler, without its stratum column ``V``."""
    return L.sample(n, seed).drop(columns="V")


class ContrastQ(ClassifierMixin, BaseEstimator):
    """The contrast law's true ``Q`` (design columns ``A, W1, W2, W3``)."""

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X)
        p = L.q_bar(X[:, 0], X[:, 1:4])
        return np.column_stack([1 - p, p])


class ContrastHazard(ClassifierMixin, BaseEstimator):
    """True bin hazards of the contrast law on the fit's own edges (columns ``W1, W2, W3, bin``)."""

    def __init__(self, edges=None):
        self.edges = edges

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X)
        e = np.asarray(self.edges)
        k = X[:, 3].astype(int)
        m = L.dose_mean(X[:, :3])
        lo = np.where(k == 0, -np.inf, e[k])
        hi = e[k + 1]
        lam = -np.expm1(norm.logsf((hi - m) / L.SIGMA) - norm.logsf((lo - m) / L.SIGMA))
        return np.column_stack([1 - lam, lam])


# ----------------------------------------------------------------------------- cells


@dataclass(frozen=True)
class Cell:
    """One declared cell (A1-plan.md, the cell table)."""

    name: str
    law: str  # "alarm" or "contrast"
    arm: str  # "a", "b", "a-lin"
    n: int
    R: int
    first_seed: int
    support: tuple[float, float]
    b: float = ALARM_B  # the law's treatment-mean W1 coefficient (alarm family only)
    fluctuation: str = "logistic"
    role: str = ""

    @property
    def oracle(self) -> bool:
        """Whether the cell's density is the near-oracle (the density check gates it)."""
        return self.arm != "b"

    @property
    def seeds(self) -> range:
        return range(self.first_seed, self.first_seed + self.R)

    def curve(self) -> DoseResponse:
        return contrast_curve() if self.law == "contrast" else alarm_curve(self.support)

    def covariates(self) -> list[str]:
        return ["W1", "W2", "W3"] if self.law == "contrast" else ["W1", "W2"]

    def sample(self, seed: int) -> pd.DataFrame:
        if self.law == "contrast":
            return contrast_sample(self.n, seed)
        return alarm_sample(self.n, seed, self.b)


CELLS: dict[str, Cell] = {
    c.name: c
    for c in (
        Cell("alarm-a-2000", "alarm", "a", 2000, 4000, 20000, ALARM_SUPPORT,
             role="G1, G2, G4, C-interior"),
        Cell("alarm-a-4000", "alarm", "a", 4000, 4000, 40000, ALARM_SUPPORT,
             role="G3, fix acceptance"),
        Cell("alarm-a-1000", "alarm", "a", 1000, 1600, 10000, ALARM_SUPPORT, role="reading"),
        Cell("alarm-b", "alarm", "b", 2000, 1600, 20000, ALARM_SUPPORT, role="reading"),
        Cell("alarm-a-lin", "alarm", "a-lin", 2000, 1600, 20000, ALARM_SUPPORT,
             fluctuation="linear", role="reading"),
        Cell("twin", "alarm", "a", 2000, 1600, 20000, TWIN_SUPPORT, role="reading"),
        Cell("contrast", "contrast", "a", 2000, 4000, 60000, CONTRAST_SUPPORT, role="G4"),
        Cell("dial", "alarm", "a", 900, 4000, 70000, ALARM_SUPPORT, b=DIAL_B, role="G4 (tail)"),
        # The pre-run contrast pilot (Size and runtime): 1,000 fits, seeds 91,000-91,999.
        Cell("contrast-pilot", "contrast", "a", 2000, 1000, 91000, CONTRAST_SUPPORT,
             role="pilot"),
    )
}

#: The cells the smoke step runs (every declared cell; the pilot is the contrast law again).
SMOKE_CELLS = tuple(name for name in CELLS if name != "contrast-pilot")
#: Smoke seeds (declared range 92,000-92,099): two replicates per cell, shared across cells so
#: the paired arms stay paired, and ten seeds for the b = 0.6 oracle density control.
SMOKE_SEEDS = (92000, 92001)
SMOKE_CONTROL_SEEDS = tuple(range(92010, 92020))
