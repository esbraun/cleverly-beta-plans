"""X158 A1 design test (A1-plan.md Rev 9): truths, population Kish, closed-form densities, cells.

Run: ``cd /home/user/cleverly-tmle && .venv/bin/python -m pytest -q
/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/studies/a1/test_design.py``
"""

from __future__ import annotations

import inspect
import os
import sys

import numpy as np
import pytest
from scipy import integrate
from scipy.special import expit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import truths as T  # noqa: E402
from law import (  # noqa: E402
    ALARM_SUPPORT,
    CELLS,
    DIAL_B,
    SMOKE_CONTROL_SEEDS,
    SMOKE_SEEDS,
    TWIN_SUPPORT,
    ContrastHazard,
    L,
    OracleHazard,
)
from cleverly.dose_response import equivalent_kernel  # noqa: E402

ALARM_PAIRS = [(h, a0) for a0 in (2.5, 3.5, 4.0, 4.25) for h in (0.8, 1.2)]
CONTRAST_PAIRS = [(h, a0) for a0 in (0.1, 0.25, 0.5, 4.5, 4.75, 4.9) for h in (0.4, 0.5, 1.0)]
PHI = lambda x: np.exp(-0.5 * x * x) / np.sqrt(2 * np.pi)  # noqa: E731


def _adaptive_a(fun, h, a0, support):
    """``int_support w(a) fun(a) da`` by adaptive quadrature, split at the kernel's breaks."""
    total = 0.0
    for lo, hi in zip(T.pieces(h, a0, support)[:-1], T.pieces(h, a0, support)[1:]):
        val, _ = integrate.quad(
            lambda a: float(equivalent_kernel(np.array([a]), a0, h, support)[0]) * fun(a),
            lo, hi, epsabs=1e-13, epsrel=1e-12, limit=200,
        )
        total += val
    return total


def _alarm_theta(a):
    return sum(
        p * integrate.quad(lambda u: T._qf(a, u, w2) * PHI(u), -np.inf, np.inf,
                           epsabs=1e-14, epsrel=1e-12)[0]
        for w2, p in T.W2_LAW
    )


def _contrast_theta(a):
    s = np.sqrt(0.74)
    f = -0.3 + 0.9 * np.sin(1.1 * (a - 1.5))
    c = 0.8 + 0.1 * a
    return integrate.quad(lambda u: expit(f + c * s * u) * PHI(u), -np.inf, np.inf,
                          epsabs=1e-14, epsrel=1e-12)[0]


# ------------------------------------------------------------------------------ truths


@pytest.mark.parametrize("support", [ALARM_SUPPORT, TWIN_SUPPORT])
@pytest.mark.parametrize("pair", ALARM_PAIRS)
def test_alarm_truths_match_adaptive_quadrature(pair, support):
    h, a0 = pair
    exact = T.alarm_truth(h, a0, support)
    assert exact == pytest.approx(_adaptive_a(_alarm_theta, h, a0, support), abs=1e-9)


@pytest.mark.parametrize("pair", CONTRAST_PAIRS)
def test_contrast_truths_match_adaptive_quadrature(pair):
    h, a0 = pair
    exact = T.contrast_truth(h, a0)
    assert exact == pytest.approx(_adaptive_a(_contrast_theta, h, a0, (0.0, 5.0)), abs=1e-9)


def test_dial_shares_the_alarm_truths_and_twin_differs():
    # The truth reads Q and W only; the dial changes g alone.  The twin's kernel differs at 4.0+.
    assert T.truth("dial", 0.8, 4.0) == T.truth("alarm-a-2000", 0.8, 4.0)
    assert abs(T.truth("twin", 0.8, 4.0) - T.truth("alarm-a-2000", 0.8, 4.0)) > 1e-4
    assert T.truth("twin", 0.8, 2.5) == pytest.approx(T.truth("alarm-a-2000", 0.8, 2.5), abs=1e-14)


# --------------------------------------------------------------------- population Kish

DECLARED_ALARM = {  # A1-plan.md, "What is already known": n = 1,000 / 2,000 / 4,000
    (0.8, 2.5): (358, 717, 1434),
    (0.8, 3.5): (88, 175, 350),
    (1.2, 3.5): (82, 163, 326),
    (0.8, 4.0): (16, 33, 66),
    (1.2, 4.0): (14, 29, 58),
    (0.8, 4.25): (5, 11, 21),
    (1.2, 4.25): (7, 15, 30),
}


@pytest.mark.parametrize("pair", list(DECLARED_ALARM))
def test_alarm_population_kish_matches_the_declared_table(pair):
    for n, declared in zip((1000, 2000, 4000), DECLARED_ALARM[pair]):
        value = T.population_kish("alarm", *pair, n)
        assert abs(value - declared) <= 0.5 + 1e-9, (pair, n, value)


def test_declared_one_decimal_kish():
    assert round(T.population_kish("alarm", 0.8, 4.0, 2000), 1) == 32.9
    assert round(T.population_kish("alarm", 1.2, 4.0, 2000), 1) == 29.0
    dial = lambda h, a0: round(T.population_kish("alarm", h, a0, 900, b=DIAL_B), 1)  # noqa: E731
    assert dial(0.8, 4.0) == 32.7 and dial(1.2, 4.0) == 29.8
    assert dial(0.8, 3.5) == 127.5 and dial(1.2, 3.5) == 137.0
    c = lambda h, a0: round(T.population_kish("contrast", h, a0, 2000), 1)  # noqa: E731
    assert c(0.4, 0.1) == c(0.4, 4.9) == 31.9
    assert c(1.0, 0.5) == c(1.0, 4.5) == 174.8
    assert round(c(0.5, 0.25)) == round(c(0.5, 4.75)) == 73
    # Declared "(1.0, 0.1) (75)": the closed form reads 74.1.
    assert abs(c(1.0, 0.1) - 75) < 1.0


@pytest.mark.parametrize("b,support", [(0.6, ALARM_SUPPORT), (DIAL_B, ALARM_SUPPORT),
                                       (0.6, TWIN_SUPPORT)])
@pytest.mark.parametrize("pair", [(0.8, 3.5), (1.2, 4.0), (0.8, 4.25)])
def test_alarm_population_kish_matches_adaptive_quadrature(pair, b, support):
    h, a0 = pair

    def inverse_g(a):  # E_W[1/g(a | W)] integrated numerically over W1, not by the closed form
        return sum(
            p * integrate.quad(lambda u: PHI(u) / PHI(a - 2.5 - b * u + 0.5 * w2), -12, 12,
                               epsabs=1e-12, epsrel=1e-11, limit=200)[0]
            for w2, p in T.W2_LAW
        )

    lo_hi = list(zip(T.pieces(h, a0, support)[:-1], T.pieces(h, a0, support)[1:]))
    w = lambda a: float(equivalent_kernel(np.array([a]), a0, h, support)[0])  # noqa: E731
    first = sum(integrate.quad(lambda a: abs(w(a)), lo, hi, epsrel=1e-12)[0] for lo, hi in lo_hi)
    second = sum(integrate.quad(lambda a: w(a) ** 2 * inverse_g(a), lo, hi, epsrel=1e-10)[0]
                 for lo, hi in lo_hi)
    adaptive = 2000 * first * first / second
    assert T.population_kish("alarm", h, a0, 2000, b=b, support=support) == pytest.approx(
        adaptive, rel=1e-7)


@pytest.mark.parametrize("pair", CONTRAST_PAIRS)
def test_contrast_population_kish_against_adaptive_and_registered(pair):
    h, a0 = pair
    support = (0.0, 5.0)
    # int |w| by adaptive quadrature (the kernel changes sign near the boundary).
    lo_hi = list(zip(T.pieces(h, a0, support)[:-1], T.pieces(h, a0, support)[1:]))
    w = lambda a: float(equivalent_kernel(np.array([a]), a0, h, support)[0])  # noqa: E731
    first = sum(integrate.quad(lambda a: abs(w(a)), lo, hi, epsabs=1e-14, epsrel=1e-13,
                               limit=200)[0] for lo, hi in lo_hi)
    assert T.abs_weight_integral(h, a0, support) == pytest.approx(first, rel=1e-10)
    # E_W[1/g] on the two-dimensional rule against the registered three-dimensional one.
    grid, mass = L._w_rule()
    a = np.linspace(0.0, 5.0, 11)
    z = (a[None, :] - L.dose_mean(grid)[:, None]) / L.SIGMA
    registered = mass @ (L.SIGMA * np.sqrt(2 * np.pi) * np.exp(0.5 * z * z))
    np.testing.assert_allclose(T.contrast_inverse_g(a), registered, rtol=1e-5)
    # The registered expected_kish does not split |w| at its sign change: 2e-4 relative at most.
    assert T.population_kish("contrast", h, a0, 2000) == pytest.approx(
        L.expected_kish(h, a0, 2000), rel=5e-4)


def test_kish_table_covers_every_pair_law_and_n():
    table = T.kish_table()
    keys = {(law, h, a0, n) for law, h, a0, n, _ in table}
    for h, a0 in ALARM_PAIRS:
        for n in (1000, 2000, 4000):
            assert ("alarm", h, a0, n) in keys
        assert ("twin", h, a0, 2000) in keys and ("dial", h, a0, 900) in keys
    for h, a0 in CONTRAST_PAIRS:
        assert ("contrast", h, a0, 2000) in keys
    # Population Kish is linear in n.
    assert T.population_kish("alarm", 0.8, 4.0, 4000) == pytest.approx(
        2 * T.population_kish("alarm", 0.8, 4.0, 2000), rel=1e-12)


# ------------------------------------------------------------ closed-form densities


def test_closed_form_g_is_coded_independently_of_the_oracle_hazards():
    for fun in (T.g_alarm, T.g_contrast):
        src = inspect.getsource(fun)
        for token in ("Oracle", "Hazard", "norm.", "logsf", "L.", "dose_mean", "law."):
            assert token not in src, (fun.__name__, token)


def test_closed_form_g_integrates_to_one():
    rng = np.random.default_rng(0)
    for w1, w2 in rng.normal(size=(3, 2)):
        val = integrate.quad(lambda a: T.g_alarm(a, w1, float(w2 > 0), DIAL_B), -np.inf, np.inf)[0]
        assert val == pytest.approx(1.0, abs=1e-10)
    W = rng.normal(size=3)
    assert integrate.quad(lambda a: T.g_contrast(a, W), -np.inf, np.inf)[0] == pytest.approx(1.0)


def _bin_probabilities(hazard, X_cov, n_bins):
    """Bin probabilities ``lambda_k prod_{j<k}(1 - lambda_j)`` the hazard classifier implies."""
    rows = []
    for k in range(n_bins):
        lam = hazard.predict_proba(np.column_stack([X_cov, np.full(len(X_cov), k)]))[:, 1]
        rows.append(lam)
    lam = np.array(rows)  # (bins, rows)
    surv = np.vstack([np.ones(lam.shape[1]), np.cumprod(1 - lam, axis=0)[:-1]])
    return lam * surv


@pytest.mark.parametrize("b", [0.6, DIAL_B])
def test_oracle_hazard_bins_agree_with_the_closed_form(b):
    edges = np.linspace(-1.0, 6.0, 21)
    rng = np.random.default_rng(1)
    w1 = rng.normal(size=5)
    w2 = (rng.uniform(size=5) < 0.4).astype(float)
    probs = _bin_probabilities(OracleHazard(edges=edges, b=b), np.column_stack([w1, w2]), 20)
    for i in range(5):
        for k in range(1, 19):
            exact = integrate.quad(lambda a: T.g_alarm(a, w1[i], w2[i], b), edges[k], edges[k + 1])[0]
            assert probs[k, i] == pytest.approx(exact, rel=1e-8, abs=1e-14)


def test_oracle_density_control_has_a_witness():
    # The b = 0.6 oracle against the b = 0.45 closed form (the smoke control) disagrees.
    edges = np.linspace(-1.0, 6.0, 21)
    probs = _bin_probabilities(OracleHazard(edges=edges, b=0.6), np.array([[1.5, 0.0]]), 20)
    exact = integrate.quad(lambda a: T.g_alarm(a, 1.5, 0.0, DIAL_B), edges[15], edges[16])[0]
    assert abs(probs[15, 0] / exact - 1) > 0.1


def test_contrast_hazard_bins_agree_with_the_closed_form():
    edges = np.linspace(-2.0, 7.0, 25)
    W = np.random.default_rng(2).normal(size=(4, 3))
    probs = _bin_probabilities(ContrastHazard(edges=edges), W, 24)
    for i in range(4):
        for k in range(1, 23):
            exact = integrate.quad(lambda a: T.g_contrast(a, W[i]), edges[k], edges[k + 1])[0]
            assert probs[k, i] == pytest.approx(exact, rel=1e-8, abs=1e-14)


# ----------------------------------------------------------------------------- cells


def test_cells_match_the_declaration():
    table = {
        "alarm-a-2000": ("alarm", "a", 2000, 4000, 20000),
        "alarm-a-4000": ("alarm", "a", 4000, 4000, 40000),
        "alarm-a-1000": ("alarm", "a", 1000, 1600, 10000),
        "alarm-b": ("alarm", "b", 2000, 1600, 20000),
        "alarm-a-lin": ("alarm", "a-lin", 2000, 1600, 20000),
        "twin": ("alarm", "a", 2000, 1600, 20000),
        "contrast": ("contrast", "a", 2000, 4000, 60000),
        "dial": ("alarm", "a", 900, 4000, 70000),
        "contrast-pilot": ("contrast", "a", 2000, 1000, 91000),
    }
    assert set(CELLS) == set(table)
    for name, (law, arm, n, R, s0) in table.items():
        c = CELLS[name]
        assert (c.law, c.arm, c.n, c.R, c.first_seed) == (law, arm, n, R, s0), name
    assert CELLS["twin"].support == TWIN_SUPPORT and CELLS["dial"].b == DIAL_B
    assert CELLS["alarm-a-lin"].fluctuation == "linear"
    assert CELLS["contrast"].support == (0.0, 5.0)


def test_seed_streams_are_disjoint():
    # Arm (b), (a-lin) and the twin reuse arm (a)'s n = 2,000 draws (paired); every other
    # (law, n) stream is disjoint from the rest and from every smoke, pilot and probe seed.
    base = CELLS["alarm-a-2000"]
    for name in ("alarm-b", "alarm-a-lin", "twin"):
        c = CELLS[name]
        assert c.first_seed == base.first_seed and c.n == base.n and c.b == base.b
    streams = [set(CELLS[k].seeds) for k in CELLS if k not in ("alarm-b", "alarm-a-lin", "twin")]
    for i, a in enumerate(streams):
        for b in streams[i + 1:]:
            assert a.isdisjoint(b)
    others = (set(range(92000, 92100)) | set(range(93000, 93400)) | set(range(90000, 90160))
              | set(range(95000, 95060)) | set(range(97000, 98042)) | set(range(1000, 1200)))
    for a in streams:
        assert a.isdisjoint(others)
    assert set(SMOKE_SEEDS) | set(SMOKE_CONTROL_SEEDS) <= set(range(92000, 92100))
