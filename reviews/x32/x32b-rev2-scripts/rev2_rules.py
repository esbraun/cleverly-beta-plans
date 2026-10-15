"""Shared machinery of the X32b rev 2 probes: the family-wise allocation and the n rule.

Run every script from any directory as ``python <script>.py`` with the cleverly checkout at
bc22d20c on PYTHONPATH.  Imports the X32a sizing functions unchanged and the Kim influence
functions of ipsi_law_check.py (a copy of reviews/x32/x32b-scripts/ipsi_law_check.py that
sits in this directory).
"""
from __future__ import annotations

import io
import contextlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

import numpy as np
from scipy.stats import norm

with contextlib.redirect_stdout(io.StringIO()):
    import ipsi_law_check as K
from tests.studies import ltmle_repeated_law as L
from tests.studies import ltmle_repeated_properties as P

MARGINS = P.STUDY.margins
Z99 = float(norm.ppf(0.5 + MARGINS.confidence_level / 2.0))
BIAS_MARGIN = MARGINS.standardized_bias

# ------------------------------------------------------------------ allocation (M4)
STUDY_PASS = 0.95
#: Share reserved for every discrimination check (controls that must miss, paired
#: displacements, derived calibration controls, the C4 pointwise control).
DISCRIMINATION_PASS = 0.999
#: Each of the three sized instruments: primary, calibration, property bias checks.
SIZED_PASS = (STUDY_PASS / DISCRIMINATION_PASS) ** (1.0 / 3.0)
#: The primary splits its share between the coverage clause and the bias clause.
PRIMARY_COVERAGE_PASS = SIZED_PASS ** 0.5
PRIMARY_BIAS_PASS = SIZED_PASS ** 0.5

#: The n rule reads the bias clause at this many replications: the floor that the
#: pilot-free clauses (a) and (b) of the primary rule set (coverage floor 0.99 at 0.93).
ESCALATION_REFERENCE_REPLICATES = 2_400
#: The C6 n rule reads the calibration rule at this many replications (X32a's size).
CALIBRATION_REFERENCE_REPLICATES = 8_000


def bias_pass(bias: np.ndarray, replicates: int) -> np.ndarray:
    """Vectorized ``bias_equivalent_probability``."""
    root = np.sqrt(replicates)
    b = np.asarray(bias, dtype=float)
    return norm.cdf(root * (BIAS_MARGIN - b) - Z99) - norm.cdf(-root * (BIAS_MARGIN + b) + Z99)


# ------------------------------------------------------------------ label correlations
_IPSI_PATHS = L.with_latent(L.BINARY.paths)
_IPSI_W = _IPSI_PATHS["p"].to_numpy()
_KIM: dict[tuple[float, int], np.ndarray] = {}


def _kim(delta: float, h: int) -> np.ndarray:
    if (delta, h) not in _KIM:
        psi, phi, _ = K.eif(_IPSI_PATHS, _IPSI_W, delta, h)
        _KIM[(delta, h)] = phi - psi
    return _KIM[(delta, h)]


def ipsi_correlations(labels: list[tuple[float, int, float | None]]) -> np.ndarray:
    """Correlation of the Kim influence curves of ``(delta, h, reference)`` labels."""
    curves = []
    for delta, h, ref in labels:
        curve = _kim(delta, h)
        if ref is not None:
            curve = curve - _kim(ref, h)
        curves.append(curve)
    s = np.array(curves)
    cov = (s * _IPSI_W) @ s.T
    sd = np.sqrt(np.diag(cov))
    return cov / np.outer(sd, sd)


def sdr_correlations(labels: list[str]) -> np.ndarray:
    """X32a's label correlations (SDR and LTMLE share the efficient influence curve)."""
    return P.label_correlations(labels)


IPSI_PRIMARY = [(d, h, None) for d in (0.5, 1.0, 2.0) for h in (1, 2, 3)] + [
    (d, h, 1.0) for d in (0.5, 2.0) for h in (1, 2, 3)
]
SDR_PRIMARY = [
    "never_t1", "never_t2", "never_t3", "always_t1", "always_t2", "always_t3", "rule_t2",
    "rule_t3", "always_vs_never_t1", "always_vs_never_t2", "always_vs_never_t3",
    "rule_vs_never_t2", "rule_vs_never_t3",
]


def doubled(corr: np.ndarray) -> np.ndarray:
    """Positive and control arm of each label: X32a counts them as one label."""
    return np.kron(np.ones((2, 2)), corr)


# ------------------------------------------------------------------ the n rule (H1)
def rule_probability(values: list[np.ndarray], noise: list[np.ndarray], replicates: int) -> float:
    """Pooled predictive probability that every bias check of ``values`` passes."""
    groups = [P.PilotGroup(v, c) for v, c in zip(values, noise)]
    tau = P.heterogeneity_bound(groups)
    return P.pooled_pass_probability(groups, tau, lambda b: bias_pass(b, replicates))


def simulate_rule(
    corrs: list[np.ndarray],
    pilot: int,
    target: float,
    *,
    replicates: int = ESCALATION_REFERENCE_REPLICATES,
    common_bias: float = 0.0,
    one_cell_bias: float = 0.0,
    sims: int = 4_000,
    seed: int = 20261014,
) -> tuple[float, float]:
    """P(the n rule fires) and its Monte Carlo standard error, under the stated true bias.

    The pilot bias of each cell is its true standardized bias plus noise with covariance
    ``corr / pilot`` (X32a ``property_bias_groups``); groups are independent.
    """
    rng = np.random.default_rng(seed)
    chol = [np.linalg.cholesky(c + 1e-12 * np.eye(len(c))) for c in corrs]
    noise = [c / pilot for c in corrs]
    fires = 0
    for _ in range(sims):
        values = []
        for gi, ch in enumerate(chol):
            truth = np.full(len(ch), common_bias)
            if gi == 0 and one_cell_bias:
                truth[0] += one_cell_bias
            values.append(truth + ch @ rng.standard_normal(len(ch)) / np.sqrt(pilot))
        if rule_probability(values, noise, replicates) < target:
            fires += 1
    p = fires / sims
    return p, float(np.sqrt(max(p * (1 - p), 1e-12) / sims))
