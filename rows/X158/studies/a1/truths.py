"""X158 A1: exact truths, population Kish sizes and closed-form densities (A1-plan.md Rev 9).

- Alarm-family truths (alarm law, dial, twin): a two-point ``W2`` x Gauss-Hermite ``W1`` x
  Gauss-Legendre rule in ``a`` on the pieces between the support's ends and ``a0 +- h``.  The
  smoothed truth reads ``Q`` and ``W`` only, so the dial (same ``Q`` and ``W``) shares the alarm
  law's truths; the twin's differ through its kernel on ``[0.5, 5.5]``.
- Contrast-law truths: the registered ``tests/studies/dose_response_law.py:smoothed``.
- Population Kish: ``n (int |w|)^2 / int w^2 E_W[1/g(a | W)]``.  On the alarm family
  ``E_W[1/g(a | W)] = sqrt(2 pi) sum_{w2} p(w2) (1 - b^2)^{-1/2} exp(c(a, w2)^2 / (2 (1 - b^2)))``
  with ``c = a - 2.5 + 0.5 w2``; on the contrast law a two-dimensional Gauss-Hermite rule over
  ``(W1, W2 - W3)``, written here without the registered module's three-dimensional rule.
- The closed-form ``g`` of each law, for the oracle density check.  It is coded here from the
  law's definition and shares no code with the oracle hazards in ``law.py``.

``test_design.py`` recomputes the truths and the Kish sizes with adaptive quadrature.
"""

from __future__ import annotations

import itertools
from functools import cache

import numpy as np
from scipy.optimize import brentq

from law import (
    ALARM_B,
    ALARM_SUPPORT,
    CELLS,
    CONTRAST_SUPPORT,
    DIAL_B,
    TWIN_SUPPORT,
    L,
)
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


# ------------------------------------------------------------------------------ truths


@cache
def alarm_truth(h: float, a0: float, support: tuple[float, float] = ALARM_SUPPORT) -> float:
    """``int w_{h,a0}(a) E_W Q(a, W) da`` on the alarm law's ``Q`` and ``W`` (dial and twin too)."""
    a, da = dose_rule(h, a0, support)
    w = equivalent_kernel(a, a0, h, support)
    theta = sum(p * (_qf(a[:, None], _GH_X[None, :], w2) @ _GH_W) for w2, p in W2_LAW)
    return float(np.sum(da * w * theta))


@cache
def contrast_truth(h: float, a0: float) -> float:
    """The registered contrast-law truth."""
    return float(L.smoothed(h, a0))


def truth(cell_name: str, h: float, a0: float) -> float:
    cell = CELLS[cell_name]
    if cell.law == "contrast":
        return contrast_truth(h, a0)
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


def contrast_inverse_g(a: np.ndarray) -> np.ndarray:
    """``E_W[1/g(a | W)]`` on the contrast law: ``m = 2.5 + 0.7 tanh W1 + 0.4 tanh D``, ``D ~ N(0, 2)``."""
    w1 = _GH2_X[:, None]
    d = np.sqrt(2.0) * _GH2_X[None, :]
    m = (2.5 + 0.7 * np.tanh(w1) + 0.4 * np.tanh(d)).ravel()
    mass = (_GH2_W[:, None] * _GH2_W[None, :]).ravel()
    s = 1.5
    z = (np.asarray(a)[:, None] - m[None, :]) / s
    return (s * SQRT2PI * np.exp(0.5 * z * z)) @ mass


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


def population_kish(law: str, h: float, a0: float, n: int, *, b: float = ALARM_B,
                    support: tuple[float, float] = ALARM_SUPPORT) -> float:
    if law == "contrast":
        support = CONTRAST_SUPPORT
    a, da = dose_rule(h, a0, support)
    w = equivalent_kernel(a, a0, h, support)
    inv = contrast_inverse_g(a) if law == "contrast" else alarm_inverse_g(a, b)
    first = abs_weight_integral(h, a0, support)
    return float(n * first * first / ((w * w * inv) @ da))


@cache
def cell_population_kish(cell_name: str, h: float, a0: float) -> float:
    cell = CELLS[cell_name]
    return population_kish(cell.law, h, a0, cell.n, b=cell.b, support=cell.support)


def kish_table() -> list[tuple[str, float, float, int, float]]:
    """``(law, h, a0, n, population Kish)`` for every pair, law and n of the design."""
    out = []
    for name, b, support, ns in (
        ("alarm", ALARM_B, ALARM_SUPPORT, (1000, 2000, 4000)),
        ("twin", ALARM_B, TWIN_SUPPORT, (2000,)),
        ("dial", DIAL_B, ALARM_SUPPORT, (900,)),
    ):
        for a0 in (2.5, 3.5, 4.0, 4.25):
            for h in (0.8, 1.2):
                for n in ns:
                    out.append((name, h, a0, n, population_kish("alarm", h, a0, n, b=b,
                                                                support=support)))
    for a0 in (0.1, 0.25, 0.5, 4.5, 4.75, 4.9):
        for h in (0.4, 0.5, 1.0):
            out.append(("contrast", h, a0, 2000, population_kish("contrast", h, a0, 2000)))
    return out


# ------------------------------------------------------------ closed-form densities


def g_alarm(a, w1, w2, b: float) -> np.ndarray:
    """``g(a | W)`` of the alarm family: ``A = 2.5 + b W1 - 0.5 W2 + N(0, 1)``."""
    z = np.asarray(a) - (2.5 + b * np.asarray(w1) - 0.5 * np.asarray(w2))
    return np.exp(-0.5 * z * z) / SQRT2PI


def g_contrast(a, W) -> np.ndarray:
    """``g(a | W)`` of the contrast law: ``A = 2.5 + 0.7 tanh W1 + 0.4 tanh(W2 - W3) + 1.5 N(0, 1)``."""
    W = np.asarray(W)
    m = 2.5 + 0.7 * np.tanh(W[..., 0]) + 0.4 * np.tanh(W[..., 1] - W[..., 2])
    z = (np.asarray(a) - m) / 1.5
    return np.exp(-0.5 * z * z) / (1.5 * SQRT2PI)


def true_density(cell_name: str, frame, *, b: float | None = None):
    """``g(a, i)``: the cell's true density at doses ``a`` (broadcast against the rows)."""
    cell = CELLS[cell_name]
    if cell.law == "contrast":
        W = frame[["W1", "W2", "W3"]].to_numpy()
        return lambda a: g_contrast(a, W if np.ndim(a) <= 1 else W[:, None, :])
    w1 = frame["W1"].to_numpy()
    w2 = frame["W2"].to_numpy()
    bb = cell.b if b is None else b
    return lambda a: (g_alarm(a, w1, w2, bb) if np.ndim(a) <= 1
                      else g_alarm(a, w1[:, None], w2[:, None], bb))
