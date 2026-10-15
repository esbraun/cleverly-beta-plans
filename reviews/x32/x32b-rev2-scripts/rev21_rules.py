"""Shared machinery of the X32b rev 2.1 probes: the union-bound allocation (C4), the n rule
with its per-cell clause (C2), and the calibration rule with its declared cap (C1).

Run every script from any directory as ``python <script>.py`` with the cleverly checkout at
bc22d20c on PYTHONPATH.  Builds on rev2_rules.py (label correlations, the vectorized bias
check) and on the X32a sizing functions, unchanged.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import binom, norm

import rev2_rules as R2
from rev2_rules import K, L, P, MARGINS, Z99, bias_pass, doubled, ipsi_correlations, sdr_correlations  # noqa: F401
from rev2_rules import IPSI_PRIMARY, SDR_PRIMARY  # noqa: F401

# ------------------------------------------------------------------ allocation (C4)
# The study fails when any gated verdict fails.  The union bound holds under any dependence:
# P(study fails) <= the sum of the failure probabilities of its parts.
STUDY_FAIL = 0.05
DISCRIMINATION_FAIL = 0.001  # every discrimination check together; each of k gets 0.001 / k
SIZED_FAIL = (STUDY_FAIL - DISCRIMINATION_FAIL) / 3.0  # primary, calibration, property each
SIZED_SHARE = 1.0 - SIZED_FAIL
PRIMARY_CLAUSE_SHARE = 1.0 - SIZED_FAIL / 2.0  # coverage clause and bias clause each


def family_share(families: int) -> float:
    """The share of one of ``families`` property families (union bound)."""
    return 1.0 - SIZED_FAIL / families


#: IPSI calibration terms: C1, C3, C6 and the C4 joint band.  SDR adds C5.
IPSI_CALIBRATION_TERMS = 4
SDR_CALIBRATION_TERMS = 5
C6_SHARE = 1.0 - SIZED_FAIL / IPSI_CALIBRATION_TERMS

# ------------------------------------------------------------------ the n rule (H1 + C2)
R_REF = 2_400
R_MAX = 50_000
_NODES, _WEIGHTS = np.polynomial.hermite_e.hermegauss(21)
_WEIGHTS = _WEIGHTS / _WEIGHTS.sum()


def pooled_probability(values, noise, cell, tau=None) -> float:
    """X32a's pooled reading: the predictive probability that every cell passes."""
    groups = [P.PilotGroup(v, c) for v, c in zip(values, noise)]
    if tau is None:
        tau = P.heterogeneity_bound(groups)
    return P.pooled_pass_probability(groups, tau, cell)


def unpooled_probability(values, noise, cell) -> float:
    """The per-cell clause (C2): each cell alone, its true value N(pilot value, its own pilot
    noise variance), no pooling; the union bound over cells, so 1 - sum of the per-cell
    predictive failure probabilities.  Valid under any dependence between cells."""
    fail = 0.0
    for v, c in zip(values, noise):
        sd = np.sqrt(np.diag(c))
        p = cell(v[:, None] + sd[:, None] * _NODES[None, :]) @ _WEIGHTS
        fail += float(np.sum(1.0 - p))
    return 1.0 - fail


def bias_cell(replicates: int):
    return lambda b: bias_pass(b, replicates)


def n_rule_fires_ungated(values, noise, share, *, replicates=R_REF, tau=None) -> tuple[bool, bool]:
    """Rejected option (n_rule_unpooled_rejected.py): (pooled fires, ungated per-cell fires)."""
    cell = bias_cell(replicates)
    pooled = pooled_probability(values, noise, cell, tau) < share
    per_cell = unpooled_probability(values, noise, cell) < share
    return pooled, per_cell


#: Two-sided level of the outlier test in each judged group, Bonferroni over its cells.
OUTLIER_LEVEL = 0.01


def _residual_variance(noise: np.ndarray, i: int, tau: float) -> float:
    """Var(b_i - mean of the other cells) under the pilot noise and a spread tau."""
    m = noise.shape[0]
    w = np.full(m, -1.0 / (m - 1))
    w[i] = 1.0
    return float(w @ noise @ w) + tau ** 2 * (1.0 + 1.0 / (m - 1))


def robust_probability(values, noise, cell, extra=()) -> tuple[float, int]:
    """The rev 2.1 reading (C2): X32a's pooled reading, guarded by a declared outlier test.

    ``values`` and ``noise`` are the judged groups (a primary's scenarios, or one property
    family); ``extra`` are (values, noise) pairs of groups that only feed tau (the study's other
    property families).  In each judged group, the candidate is the cell with the largest
    |b_i - mean of the others| in pilot-noise units.  It is an outlier when that difference,
    over its SD with tau re-read without it (80% bound), exceeds the two-sided Bonferroni
    critical value at OUTLIER_LEVEL over the group's cells.  An outlier leaves the pooled
    reading and is read alone: true bias N(pilot bias, its own pilot noise variance).  The
    probability is 1 minus the pooled failure of the remaining cells (tau re-read without the
    outliers) minus each outlier's own failure (union bound).  Returns (probability, outliers).
    """
    judged = [(np.asarray(v, float), np.asarray(c, float)) for v, c in zip(values, noise)]
    extra = [(np.asarray(v, float), np.asarray(c, float)) for v, c in extra]

    def bound(groups):
        return P.heterogeneity_bound([P.PilotGroup(v, c) for v, c in groups])

    kept, outliers = [], []
    for k, (v, c) in enumerate(judged):
        m = len(v)
        if m < 3:
            kept.append((v, c))
            continue
        noise_sd = np.array([np.sqrt(_residual_variance(c, i, 0.0)) for i in range(m)])
        resid = np.array([v[i] - (v.sum() - v[i]) / (m - 1) for i in range(m)])
        i = int(np.argmax(np.abs(resid) / noise_sd))
        keep = np.arange(m) != i
        reduced = (v[keep], c[np.ix_(keep, keep)])
        others = [g for j, g in enumerate(judged) if j != k] + [reduced] + extra
        tau_i = bound(others)
        z = abs(resid[i]) / np.sqrt(_residual_variance(c, i, tau_i))
        if z > norm.ppf(1.0 - OUTLIER_LEVEL / (2.0 * m)):
            kept.append(reduced)
            outliers.append((v[i], c[i, i]))
        else:
            kept.append((v, c))
    tau = bound(kept + extra)
    groups = [P.PilotGroup(v, c) for v, c in kept]
    fail = 1.0 - P.pooled_pass_probability(groups, tau, cell)
    for b, var in outliers:
        fail += float(1.0 - cell(b + np.sqrt(var) * _NODES) @ _WEIGHTS)
    return 1.0 - fail, len(outliers)


def n_rule_fires(values, noise, share, *, replicates=R_REF, extra=()) -> tuple[bool, int]:
    """(fires, outliers): the rev 2.1 n rule at ``replicates``."""
    p, k = robust_probability(values, noise, bias_cell(replicates), extra)
    return p < share, k


def red_bound(truths, replicates=R_REF) -> float:
    """Union bound on P(some bias gate fails) at ``replicates`` given the true biases."""
    return float(min(1.0, sum(np.sum(1.0 - bias_pass(t, replicates)) for t in truths)))


# ------------------------------------------------------------------ the C6 rule (C3)
ZA = float(norm.ppf(1.0 - MARGINS.alpha / 2.0))


def wald_coverage(ratio, bias):
    """Coverage of the Wald interval at SE ratio ``ratio`` and standardized bias ``bias``."""
    return norm.cdf(ZA * ratio - bias) - norm.cdf(-ZA * ratio - bias)


def coverage_half(replicates: int):
    """The coverage half of the calibration gate at SE ratio 1, as a function of the bias."""
    acc = P._accepted_counts(replicates)

    def cell(b):
        c = wald_coverage(1.0, np.asarray(b, dtype=float))
        return binom.cdf(acc[1], replicates, c) - binom.cdf(acc[0] - 1, replicates, c)

    return cell


# ------------------------------------------------------------------ the calibration rule (C1)
STEP = P.BUDGET_STEP
COARSE = tuple(range(4_000, R_MAX + 1, 4_000)) + (R_MAX,)


def calibration_fail(replicates: int, groups, tau) -> float:
    """Union bound over arms of the predictive failure probability; X32a's pooled reading
    within each arm, at the bias-aware coverage half with the bias at 0."""
    total = 0.0
    for g in groups:
        total += 1.0 - P.pooled_pass_probability([g], tau, lambda r: P._calibration_pass(replicates, r))
    return total


def calibration_size(groups, tau, budget=SIZED_FAIL) -> tuple[int, bool]:
    """(R, met).  The smallest multiple of 400 whose union failure bound is within ``budget``;
    if none up to R_MAX, R_MAX and met = False (the declared cap: the gate decides)."""
    hit = None
    previous = 0
    for r in COARSE:
        if calibration_fail(r, groups, tau) <= budget:
            hit = r
            break
        previous = r
    if hit is None:
        return R_MAX, False
    lo, hi = previous // STEP, hit // STEP  # fail(lo*STEP) > budget >= fail(hi*STEP)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if calibration_fail(mid * STEP, groups, tau) <= budget:
            hi = mid
        else:
            lo = mid
    return hi * STEP, True


def gate_red_bound(replicates: int, true_ratios) -> float:
    """Union bound on P(some calibration cell fails its two-sided gate) at the true ratios."""
    return float(min(1.0, sum(np.sum(1.0 - P._calibration_pass(replicates, np.asarray(t))) for t in true_ratios)))


SHARES_TEXT = (
    f"union-bound shares: discrimination {1 - DISCRIMINATION_FAIL}; each sized instrument "
    f"{SIZED_SHARE:.6f}; primary clause {PRIMARY_CLAUSE_SHARE:.6f}; IPSI family (F = 3) "
    f"{family_share(3):.6f}; SDR family (F = 6) {family_share(6):.6f}; C6 {C6_SHARE:.6f}; "
    f"study failure bound {DISCRIMINATION_FAIL + 3 * SIZED_FAIL:.6f}"
)
_ = R2  # rev 2 constants stay importable for comparison
