"""Fix-9 rev 2 scratch: four dose laws with exact masses, ratio, EIF and truth.

Common: W1 ~ N(0,1), W2 ~ Bern(1/2), c(W) = 1 + 0.5 W1 + 0.5 W2, Y = Q0(A, W) + N(0, 1),
Q0(a, w) = 0.5 a - 0.1 a^2 + w1 + 0.5 w2 + 0.3 a w1, policy Shift(+1) (cap 4.5 on T).
G: A | W ~ N(c, 1.5^2).   T: G truncated to [-2, 4.5], Shift(1, cap=4.5).
C (contaminated): A | W ~ (1 - EPS) N(c, 1.5^2) + EPS N(20, 1.5^2), EPS = 0.0015.
S (t5): A = c + 1.5 * t_5.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.stats import norm, t as tdist

SIGMA, DELTA, LO, HI, EPS, FAR, FAR_SD, DF = 1.5, 1.0, -2.0, 4.5, 0.0015, 20.0, 1.5, 5
NAMES = ("G", "T", "C", "S")


def c_of(w1, w2):
    return 1.0 + 0.5 * np.asarray(w1, float) + 0.5 * np.asarray(w2, float)


def q0(a, w1, w2):
    a = np.asarray(a, float)
    return 0.5 * a - 0.1 * a**2 + w1 + 0.5 * w2 + 0.3 * a * w1


def cdf(law, x, c):
    x = np.asarray(x, float)
    if law in ("G", "T"):
        F = norm.cdf((x - c) / SIGMA)
        if law == "T":
            lo, hi = norm.cdf((LO - c) / SIGMA), norm.cdf((HI - c) / SIGMA)
            F = np.clip((F - lo) / (hi - lo), 0.0, 1.0)
        return F
    if law == "C":
        return (1 - EPS) * norm.cdf((x - c) / SIGMA) + EPS * norm.cdf((x - FAR) / FAR_SD)
    return tdist.cdf((x - c) / SIGMA, DF)


def pdf(law, x, c):
    x = np.asarray(x, float)
    if law == "G":
        return norm.pdf((x - c) / SIGMA) / SIGMA
    if law == "T":
        lo, hi = norm.cdf((LO - c) / SIGMA), norm.cdf((HI - c) / SIGMA)
        return np.where((x >= LO) & (x <= HI), norm.pdf((x - c) / SIGMA) / SIGMA / (hi - lo), 0.0)
    if law == "C":
        return (1 - EPS) * norm.pdf((x - c) / SIGMA) / SIGMA + EPS * norm.pdf((x - FAR) / FAR_SD) / FAR_SD
    return tdist.pdf((x - c) / SIGMA, DF) / SIGMA


def draw(law, n, seed):
    rng = np.random.default_rng(seed)
    w1 = rng.standard_normal(n)
    w2 = rng.integers(0, 2, n).astype(float)
    c = c_of(w1, w2)
    if law == "G":
        a = c + SIGMA * rng.standard_normal(n)
    elif law == "T":
        lo, hi = norm.cdf((LO - c) / SIGMA), norm.cdf((HI - c) / SIGMA)
        a = c + SIGMA * norm.ppf(lo + (hi - lo) * rng.random(n))
    elif law == "C":
        far = rng.random(n) < EPS
        a = np.where(far, FAR + FAR_SD * rng.standard_normal(n), c + SIGMA * rng.standard_normal(n))
    else:
        a = c + SIGMA * rng.standard_t(DF, n)
    y = q0(a, w1, w2) + rng.standard_normal(n)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y})


def shifted(law, a):
    a = np.asarray(a, float)
    if law == "T":
        return np.where(a + DELTA <= HI, a + DELTA, a)
    return a + DELTA


def ratio_from(law, dens, a):
    """r = g(a - delta)/g(a) (moved piece) + 1{held}, from any density reader dens(values)."""
    a = np.asarray(a, float)
    den = dens(a)
    num = dens(a - DELTA)
    if law == "T":
        num = num * (a <= HI)
    out = np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0)
    if law == "T":
        out = out + (a > HI - DELTA)
    return out


def r0(law, a, w1, w2):
    c = c_of(w1, w2)
    return ratio_from(law, lambda v: pdf(law, v, c), a)


def eif(law, frame, psi):
    w1, w2, a, y = (frame[k].to_numpy(float) for k in ("W1", "W2", "A", "Y"))
    return r0(law, a, w1, w2) * (y - q0(a, w1, w2)) + q0(shifted(law, a), w1, w2) - psi


def truth(law, n=4_000_000, seed=99):
    f = draw(law, n, seed)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    psi = float(q0(shifted(law, a), w1, w2).mean())
    return psi, float(eif(law, f, psi).std())


def bin_probs(law, edges, c):
    e = np.asarray(edges, float)
    F = cdf(law, e[None, :], c[:, None])
    F[:, 0] = 0.0
    F[:, -1] = 1.0
    p = np.clip(np.diff(F, axis=1), 1e-300, None)
    return p / p.sum(axis=1, keepdims=True)
