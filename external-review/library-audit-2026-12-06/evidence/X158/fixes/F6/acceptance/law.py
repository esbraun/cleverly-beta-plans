"""X158-F6 acceptance study: laws, learners and declared cells (declaration.md).

Self-contained: the alarm-family law, its oracle ``Q`` and near-oracle hazards are A1's
(``external-review/library-audit-2026-12-06/evidence/X158/studies/a1/law.py``), with two changes.  Both hazards read the bin from the design's
last column (A1 hardcoded column 2 or 3, which breaks once ``V`` joins the covariates), and the
contrast law is the registered ``tests/studies/dose_response_law.py`` with ``V`` kept, so the
``strata`` cell fits ``strata=["V"]`` on it.  ``MisQ`` is pilot 2's misspecified outcome
learner (``external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/pilots/p02_fitted.py``): a logistic regression on ``A, W1`` only.

The doses are A1's plus the doses that populate each node-Kish band from 45 to 120 at the
cell's ``n`` (declaration.md, "Cells and doses"; ``truths.population_kish`` gives the values).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression

TMLE_ROOT = "/home/user/cleverly-tmle"
if TMLE_ROOT not in sys.path:
    sys.path.insert(0, TMLE_ROOT)

from cleverly.dose_response import DoseResponse  # noqa: E402
from tests.studies import dose_response_law as L  # noqa: E402

#: The cleverly-tmle commit the study runs at (branch claude/project-thread-gkxxdp).
PINNED_COMMIT = "dd485959"
#: The provisional node-Kish floor the band rule reads (the library default at the commit).
FLOOR = 60.0

ALARM_SUPPORT = (0.5, 4.5)
TWIN_SUPPORT = (0.5, 5.5)
CONTRAST_SUPPORT = (0.0, 5.0)
ALARM_BANDWIDTHS = (0.8, 1.2)
CONTRAST_BANDWIDTHS = (0.4, 0.5, 1.0)
STRATA_BANDWIDTHS = (0.5, 1.0)
ALARM_B = 0.6
DIAL_B = 0.45


# ------------------------------------------------------------------------- alarm law


def Qf(a, w1, w2):
    """The alarm law's outcome regression."""
    return 1 / (1 + np.exp(-(-0.5 + 0.6 * np.sin(a) + 0.5 * w1 - 0.4 * w2)))


def alarm_sample(n: int, seed: int, b: float = ALARM_B) -> pd.DataFrame:
    """The alarm law with the treatment mean's ``W1`` coefficient ``b``."""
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


class MisQ(ClassifierMixin, BaseEstimator):
    """Pilot 2's misspecified ``Q``: a logistic regression on ``A, W1`` (``W2`` dropped)."""

    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X)
        self.m_ = LogisticRegression(C=1e6, max_iter=1000).fit(X[:, :2], y)
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        return self.m_.predict_proba(np.asarray(X)[:, :2])


def _bin(X: np.ndarray) -> np.ndarray:
    """The bin index, the design's last column; refuses a design that is not index-only."""
    k = X[:, -1]
    if not np.array_equal(k, np.round(k)):
        raise ValueError("the hazard design does not end at the bin index")
    return k.astype(int)


class OracleHazard(ClassifierMixin, BaseEstimator):
    #: The pooled design then ends at the bin index (no drop-first indicator block), so the
    #: last column is the bin (``cleverly.learners.density.INDEX_ONLY``).
    bin_design = "index"
    """True bin hazards on the fit's own edges (columns ``W1, W2, ..., bin``), mean ``2.5 + b W1 - 0.5 W2``."""

    def __init__(self, edges=None, b=ALARM_B):
        self.edges = edges
        self.b = b

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X)
        e = np.asarray(self.edges)
        k = _bin(X)
        m = 2.5 + self.b * X[:, 0] - 0.5 * X[:, 1]
        lo = np.where(k == 0, -np.inf, e[k])
        hi = e[k + 1]
        lam = -np.expm1(norm.logsf(hi - m) - norm.logsf(lo - m))
        return np.column_stack([1 - lam, lam])


# ---------------------------------------------------------------------- contrast law


class ContrastQ(ClassifierMixin, BaseEstimator):
    """The registered law's true ``Q`` (design columns ``A, W1, W2, W3[, V]``)."""

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X)
        p = L.q_bar(X[:, 0], X[:, 1:4])
        return np.column_stack([1 - p, p])


class ContrastHazard(ClassifierMixin, BaseEstimator):
    bin_design = "index"  # the design ends at the bin index, as for ``OracleHazard``
    """True bin hazards of the registered law (columns ``W1, W2, W3[, V], bin``)."""

    def __init__(self, edges=None):
        self.edges = edges

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X)
        e = np.asarray(self.edges)
        k = _bin(X)
        m = L.dose_mean(X[:, :3])
        lo = np.where(k == 0, -np.inf, e[k])
        hi = e[k + 1]
        lam = -np.expm1(norm.logsf((hi - m) / L.SIGMA) - norm.logsf((lo - m) / L.SIGMA))
        return np.column_stack([1 - lam, lam])


# ----------------------------------------------------------------------------- cells


#: The confirmation block (declaration.md, "If 60 fails"): each cell's re-run starts at its first
#: seed + 70,000, which lands in 370,000-425,999, disjoint from the declared run and the smoke.
CONFIRM_OFFSET = 70000


@dataclass(frozen=True)
class Cell:
    """One declared cell (declaration.md, the cell table)."""

    name: str
    law: str  # "alarm" or "contrast"
    n: int
    first_seed: int
    support: tuple[float, float]
    doses: tuple[float, ...]
    bandwidths: tuple[float, ...]
    b: float = ALARM_B
    fluctuation: str = "logistic"
    outcome: str = "oracle"  # "oracle" or "mis"
    density: str = "oracle"  # "oracle" or "learned"
    strata: bool = False
    R: int = 6000
    role: str = field(default="", compare=False)

    @property
    def oracle_density(self) -> bool:
        """Whether the cell's density is the near-oracle (the density check gates it)."""
        return self.density == "oracle"

    @property
    def oracle_outcome(self) -> bool:
        return self.outcome == "oracle"

    def curve(self) -> DoseResponse:
        return DoseResponse(doses=self.doses, bandwidths=self.bandwidths, support=self.support)

    def covariates(self) -> list[str]:
        if self.law == "contrast":
            return ["W1", "W2", "W3", "V"] if self.strata else ["W1", "W2", "W3"]
        return ["W1", "W2"]

    def strata_labels(self) -> tuple[str | None, ...]:
        return ("V=0", "V=1") if self.strata else (None,)

    def seeds(self, confirm: bool = False) -> range:
        """The declared seed stream (the confirmation block when ``confirm``)."""
        first = self.first_seed + (CONFIRM_OFFSET if confirm else 0)
        return range(first, first + self.R)

    def sample(self, seed: int) -> pd.DataFrame:
        if self.law == "contrast":
            frame = L.sample(self.n, seed)
            return frame if self.strata else frame.drop(columns="V")
        return alarm_sample(self.n, seed, self.b)


A1000 = (2.5, 3.27, 3.5, 3.59, 3.68, 4.0, 4.25)
A2000 = (2.5, 3.5, 3.71, 3.80, 3.88, 4.0, 4.25)
A4000 = (2.5, 3.5, 3.77, 3.90, 4.0, 4.05, 4.25)
B2000 = (2.5, 3.5, 3.60, 3.72, 3.82, 4.0, 4.25)
TWIN = (2.5, 3.5, 3.72, 3.83, 3.91, 4.0, 4.25)
DIAL = (2.5, 3.5, 3.65, 3.78, 3.87, 4.0, 4.25)
CONTRAST = (0.1, 0.18, 0.25, 0.5, 4.5, 4.75, 4.82, 4.9)
STRATA = (0.05, 0.15, 0.25, 0.4, 2.5, 4.6, 4.75, 4.85, 4.95)

CELLS: dict[str, Cell] = {
    c.name: c
    for c in (
        Cell("alarm-a-1000", "alarm", 1000, 300000, ALARM_SUPPORT, A1000, ALARM_BANDWIDTHS),
        Cell("alarm-a-2000", "alarm", 2000, 310000, ALARM_SUPPORT, A2000, ALARM_BANDWIDTHS,
             role="C-interior"),
        Cell("alarm-a-lin", "alarm", 2000, 310000, ALARM_SUPPORT, A2000, ALARM_BANDWIDTHS,
             fluctuation="linear"),
        Cell("alarm-mis-2000", "alarm", 2000, 310000, ALARM_SUPPORT, A2000, ALARM_BANDWIDTHS,
             outcome="mis"),
        Cell("alarm-a-4000", "alarm", 4000, 320000, ALARM_SUPPORT, A4000, ALARM_BANDWIDTHS),
        Cell("alarm-b", "alarm", 2000, 310000, ALARM_SUPPORT, B2000, ALARM_BANDWIDTHS,
             density="learned"),
        Cell("twin", "alarm", 2000, 310000, TWIN_SUPPORT, TWIN, ALARM_BANDWIDTHS),
        Cell("contrast", "contrast", 2000, 330000, CONTRAST_SUPPORT, CONTRAST,
             CONTRAST_BANDWIDTHS),
        Cell("dial", "alarm", 900, 340000, ALARM_SUPPORT, DIAL, ALARM_BANDWIDTHS, b=DIAL_B),
        Cell("strata", "contrast", 4000, 350000, CONTRAST_SUPPORT, STRATA, STRATA_BANDWIDTHS,
             strata=True),
    )
}

#: Smoke seeds (declared range 360,000-360,099): two replicates per cell, shared across cells so
#: the paired arms stay paired, and ten seeds for the dial's b = 0.6 oracle density control.
SMOKE_SEEDS = (360000, 360001)
SMOKE_CONTROL_SEEDS = tuple(range(360010, 360020))
