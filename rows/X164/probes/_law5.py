"""A five-node repeated-outcome law with known truth, for X164 probes.

W ~ N(0,1); for t = 1..T: L_t ~ Bern(expit(0.3 W + 0.6 Y_{t-1} - 0.4 A_{t-1} - 0.2)),
A_t ~ Bern(expit(-0.2 + 0.5 L_t + 0.4 A_{t-1} - 0.3 W)) (bounded to [0.1, 0.9]),
C_t ~ Bern(1 - expit(-3 + 0.5 L_t)) retention, Y_t ~ Bern(expit(-0.5 + 0.8 A_t + 0.5 L_t
+ 0.9 Y_{t-1} + 0.3 W)).  The outcome is non-absorbing.  Truth by Monte Carlo of the g-formula
under static regimes (common random numbers), 4M draws.

``dense="always"`` (the X164 A1 dense control) raises the treatment intercept from -0.2 to 1.8 and
drops the clip, so most units follow ``always``; ``dense="never"`` lowers it to -2.6, so most follow
``never``.  The static-regime truths do not depend on it (a static regime never draws from g).
"""
from __future__ import annotations

import functools

import numpy as np
import pandas as pd


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def _simulate(n, rng, T, regime=None, censor=True, dense=None):
    w = rng.standard_normal(n)
    y_prev = np.zeros(n); a_prev = np.zeros(n)
    alive = np.ones(n, dtype=bool)
    cols = {"W": w}
    means = {}
    for t in range(1, T + 1):
        l = rng.binomial(1, expit(0.3 * w + 0.6 * y_prev - 0.4 * a_prev - 0.2)).astype(float)
        if dense:
            g = expit({"always": 1.8, "never": -2.6}[dense] + 0.5 * l + 0.4 * a_prev - 0.3 * w)
        else:
            g = np.clip(expit(-0.2 + 0.5 * l + 0.4 * a_prev - 0.3 * w), 0.1, 0.9)
        a = rng.binomial(1, g).astype(float) if regime is None else np.full(n, float(regime))
        mu = expit(-0.5 + 0.8 * a + 0.5 * l + 0.9 * y_prev + 0.3 * w)
        y = rng.binomial(1, mu).astype(float)
        if regime is None:
            cols[f"L{t}"] = np.where(alive, l, np.nan)
            cols[f"A{t}"] = np.where(alive, a, np.nan)
            if censor:
                keep = rng.binomial(1, 1 - expit(-3 + 0.5 * l)).astype(bool) & alive
                cols[f"C{t}"] = np.where(alive, keep.astype(float), 0.0)
                alive = keep
            cols[f"Y{t}"] = np.where(alive, y, np.nan)
        means[t] = mu
        y_prev, a_prev = y, a
    return cols, means


def draw(n, seed, T=5, censor=True, dense=None):
    cols, _ = _simulate(n, np.random.default_rng(seed), T, censor=censor, dense=dense)
    return pd.DataFrame(cols)


@functools.lru_cache
def truth(T=5, n=4_000_000, seed=12345):
    out = {}
    for regime, name in ((1, "always"), (0, "never")):
        _, means = _simulate(n, np.random.default_rng(seed), T, regime=regime)
        for t in range(1, T + 1):
            out[f"ey_regimen[{name} @ t={t}]"] = float(np.mean(means[t]))
    for t in range(1, T + 1):
        out[f"ate_regimen[always vs never @ t={t}]"] = (
            out[f"ey_regimen[always @ t={t}]"] - out[f"ey_regimen[never @ t={t}]"])
    return out


def roles(T=5, censor=True):
    kw = dict(treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W"],
              time_varying=[[f"L{t}"] for t in range(1, T + 1)])
    if censor:
        kw["censoring"] = [f"C{t}" for t in range(1, T + 1)]
    return kw
