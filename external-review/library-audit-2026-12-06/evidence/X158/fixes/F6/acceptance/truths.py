"""X158-F6 acceptance study: exact truths, population Kish sizes and closed-form densities.

A1's ``truths.py`` (``external-review/library-audit-2026-12-06/evidence/X158/studies/a1/``) with the stratified law added:

- Alarm-family truths: a two-point ``W2`` x Gauss-Hermite ``W1`` x Gauss-Legendre rule in ``a``
  on the pieces between the support's ends and ``a0 +- h``.  The dial and the misspecified-``Q``
  cell share the alarm law's ``Q`` and ``W``, so they share its truths; the twin's differ through
  its kernel on ``[0.5, 5.5]``.
- Registered-law truths: ``tests/studies/dose_response_law.py:smoothed``, with ``stratum=v`` for
  the ``strata`` cell (``E{Q(a, W) | V = v}``).
- Population Kish: ``n (int |w|)^2 / int w^2 E_W[1/g(a | W)]``, with ``n`` the stratum's
  expected rows (``n / 2`` for ``V = 1{W1 > 0}``) and ``E_W`` within the stratum (``W1`` a half
  normal).  It is a reading: the band rule keys on each fit's own node Kish.
- The closed-form ``g`` of each law, for the oracle density check, coded from the law's
  definition and sharing no code with the hazards in ``law.py``.
"""

from __future__ import annotations

import itertools
from functools import cache

import numpy as np
from scipy.optimize import brentq

from law import ALARM_SUPPORT, CELLS, L
from cleverly.dose_response import equivalent_kernel

_GL = np.polynomial.legendre.leggauss(64)
_GH_X, _GH_W = np.polynomial.hermite_e.hermegauss(80)
_GH_W = _GH_W / _GH_W.sum()
W2_LAW = ((0.0, 0.6), (1.0, 0.4))
SQRT2PI = np.sqrt(2.0 * np.pi)


def pieces(h: float, a0: float, support: tuple[float, float]) -> list[float]:
    lo, hi = support
    return sorted({lo, hi, *[p for p in (a0 - h, a0 + h) if lo < p < hi]})


def dose_rule(h: float, a0: float, support: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
    """Gauss-Legendre doses and masses on the pieces where the pair's weight is a polynomial."""
    x, wq = _GL
    A, D = [], []
    for lo, hi in itertools.pairwise(pieces(h, a0, support)):
        A.append(0.5 * (hi - lo) * x + 0.5 * (hi + lo))
        D.append(0.5 * (hi - lo) * wq)
    return np.concatenate(A), np.concatenate(D)


def _qf(a, w1, w2):
    return 1.0 / (1.0 + np.exp(-(-0.5 + 0.6 * np.sin(a) + 0.5 * w1 - 0.4 * w2)))


def _stratum_code(label: str | None) -> int | None:
    return None if label is None else int(label.split("=")[1])


# ------------------------------------------------------------------------------ truths


@cache
def alarm_truth(h: float, a0: float, support: tuple[float, float] = ALARM_SUPPORT) -> float:
    a, da = dose_rule(h, a0, support)
    w = equivalent_kernel(a, a0, h, support)
    theta = sum(p * (_qf(a[:, None], _GH_X[None, :], w2) @ _GH_W) for w2, p in W2_LAW)
    return float(np.sum(da * w * theta))


@cache
def registered_truth(h: float, a0: float, stratum: int | None = None) -> float:
    return float(L.smoothed(h, a0, stratum=stratum))


def truth(cell_name: str, h: float, a0: float, stratum: str | None = None) -> float:
    cell = CELLS[cell_name]
    if cell.law == "contrast":
        return registered_truth(h, a0, _stratum_code(stratum))
    return alarm_truth(h, a0, cell.support)


# --------------------------------------------------------------------- population Kish


def alarm_inverse_g(a: np.ndarray, b: float) -> np.ndarray:
    """Closed-form ``E_W[1/g(a | W)]`` on the alarm family with ``W1`` coefficient ``b``."""
    v = b * b
    return sum(
        p * SQRT2PI * (1.0 - v) ** -0.5 * np.exp((a - 2.5 + 0.5 * w2) ** 2 / (2.0 * (1.0 - v)))
        for w2, p in W2_LAW
    )


_GH2_X, _GH2_W = np.polynomial.hermite_e.hermegauss(60)
_GH2_W = _GH2_W / _GH2_W.sum()


def registered_inverse_g(a: np.ndarray, stratum: int | None = None) -> np.ndarray:
    """``E_W[1/g(a | W)]`` on the registered law, within stratum ``V = stratum`` if given.

    ``m = 2.5 + 0.7 tanh W1 + 0.4 tanh D`` with ``D = W2 - W3 ~ N(0, 2)`` independent of ``W1``;
    within a stratum ``W1`` is the half normal of ``L._half_normal``.
    """
    if stratum is None:
        w1, m1 = _GH2_X, _GH2_W
    else:
        w1, m1 = L._half_normal(stratum)
    d = np.sqrt(2.0) * _GH2_X
    m = (2.5 + 0.7 * np.tanh(w1)[:, None] + 0.4 * np.tanh(d)[None, :]).ravel()
    mass = (m1[:, None] * _GH2_W[None, :]).ravel()
    mass = mass / mass.sum()
    z = (np.asarray(a)[:, None] - m[None, :]) / L.SIGMA
    return (L.SIGMA * SQRT2PI * np.exp(0.5 * z * z)) @ mass


def abs_weight_integral(h: float, a0: float, support: tuple[float, float]) -> float:
    """``int |w|``, with the pieces also split where the boundary-corrected kernel changes sign."""
    breaks = pieces(h, a0, support)
    points = set(breaks)
    for lo, hi in itertools.pairwise(breaks):
        grid = np.linspace(lo, hi, 2001)
        v = equivalent_kernel(grid, a0, h, support)
        for i in np.flatnonzero(np.sign(v[:-1]) * np.sign(v[1:]) < 0):
            points.add(brentq(lambda x: float(equivalent_kernel(np.array([x]), a0, h, support)[0]),
                              grid[i], grid[i + 1], xtol=1e-15))
    x, wq = _GL
    total = 0.0
    for lo, hi in itertools.pairwise(sorted(points)):
        a = 0.5 * (hi - lo) * x + 0.5 * (hi + lo)
        total += float(np.sum(0.5 * (hi - lo) * wq * np.abs(equivalent_kernel(a, a0, h, support))))
    return total


@cache
def cell_population_kish(cell_name: str, h: float, a0: float, stratum: str | None = None) -> float:
    cell = CELLS[cell_name]
    support = cell.support
    a, da = dose_rule(h, a0, support)
    w = equivalent_kernel(a, a0, h, support)
    code = _stratum_code(stratum)
    if cell.law == "contrast":
        inv = registered_inverse_g(a, code)
        rows = cell.n / 2 if code is not None else cell.n
    else:
        inv = alarm_inverse_g(a, cell.b)
        rows = cell.n
    first = abs_weight_integral(h, a0, support)
    return float(rows * first * first / ((w * w * inv) @ da))


def kish_table() -> list[tuple[str, str | None, float, float, float]]:
    """``(cell, stratum, h, a0, population Kish)`` for every declared pair."""
    return [
        (name, s, h, a0, cell_population_kish(name, h, a0, s))
        for name, cell in CELLS.items()
        for s in cell.strata_labels()
        for a0 in cell.doses
        for h in cell.bandwidths
    ]


# ------------------------------------------------------------ closed-form densities


def g_alarm(a, w1, w2, b: float) -> np.ndarray:
    """``g(a | W)`` of the alarm family: ``A = 2.5 + b W1 - 0.5 W2 + N(0, 1)``."""
    z = np.asarray(a) - (2.5 + b * np.asarray(w1) - 0.5 * np.asarray(w2))
    return np.exp(-0.5 * z * z) / SQRT2PI


def g_registered(a, W) -> np.ndarray:
    """``g(a | W)`` of the registered law: ``A = 2.5 + 0.7 tanh W1 + 0.4 tanh(W2 - W3) + 1.5 N(0, 1)``."""
    W = np.asarray(W)
    m = 2.5 + 0.7 * np.tanh(W[..., 0]) + 0.4 * np.tanh(W[..., 1] - W[..., 2])
    z = (np.asarray(a) - m) / 1.5
    return np.exp(-0.5 * z * z) / (1.5 * SQRT2PI)


def true_density(cell_name: str, frame, *, b: float | None = None):
    """``g(a, i)``: the cell's true density at doses ``a`` (broadcast against the rows)."""
    cell = CELLS[cell_name]
    if cell.law == "contrast":
        W = frame[["W1", "W2", "W3"]].to_numpy()
        return lambda a: g_registered(a, W if np.ndim(a) <= 1 else W[:, None, :])
    w1 = frame["W1"].to_numpy()
    w2 = frame["W2"].to_numpy()
    bb = cell.b if b is None else b
    return lambda a: (g_alarm(a, w1, w2, bb) if np.ndim(a) <= 1
                      else g_alarm(a, w1[:, None], w2[:, None], bb))


def closed_form_q(cell_name: str, frame, a):
    """The cell's true ``Q`` at doses ``a`` (``(n,)``, or ``(1, K)`` against the rows)."""
    cell = CELLS[cell_name]
    if cell.law == "contrast":
        W = frame[["W1", "W2", "W3"]].to_numpy()
        if np.ndim(a) == 1:
            return L.q_bar(a, W)
        return np.column_stack([L.q_bar(np.full(len(W), x), W) for x in np.ravel(a)])
    w1 = frame["W1"].to_numpy()
    w2 = frame["W2"].to_numpy()
    if np.ndim(a) == 1:
        return Qf_rows(a, w1, w2)
    return Qf_rows(a, w1[:, None], w2[:, None])


Qf_rows = _qf
