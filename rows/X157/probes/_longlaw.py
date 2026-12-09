"""A T-node longitudinal law with binary L_t, A_t and binary end-of-study Y; logistic pi_t in
(W, L_t, A_{t-1}). Truth under an odds tilt computed by forward Monte Carlo with true pi."""
import numpy as np
import pandas as pd

def expit(x):
    return 1 / (1 + np.exp(-x))

def _simulate(n, T, rng, factors=None, censor=False):
    W = rng.normal(size=n)
    A_prev = np.zeros(n); L_prev = np.zeros(n)
    cols = {"W": W}
    alive = np.ones(n, bool)
    for t in range(T):
        L = rng.binomial(1, expit(0.3 * W + 0.6 * A_prev - 0.4 * L_prev))
        pi = expit(-0.2 + 0.7 * W + 0.8 * L + 0.9 * A_prev - 0.3)
        if factors is not None:
            d = factors[t] if np.ndim(factors) else factors
            pi = d * pi / (d * pi + 1 - pi)
        A = rng.binomial(1, pi)
        if censor:  # nodes after dropout are unrecorded
            cols[f"L{t}"], cols[f"A{t}"] = np.where(alive, L, np.nan), np.where(alive, A, np.nan)
        else:
            cols[f"L{t}"], cols[f"A{t}"] = L, A
        if censor:
            c = rng.binomial(1, expit(2.5 - 0.3 * W - 0.4 * A))  # 1 = remains observed
            alive &= c.astype(bool)
            cols[f"C{t}"] = alive.astype(int)
        A_prev, L_prev = A, L
    Y = rng.binomial(1, expit(-0.5 + 0.4 * W + 0.5 * A_prev + 0.6 * L_prev + 0.2 * cols["A0"]))
    if censor:
        Y = np.where(alive, Y, np.nan)
    cols["Y"] = Y
    return pd.DataFrame(cols)

def sample(n, T=5, seed=0, censor=False):
    return _simulate(n, T, np.random.default_rng(seed), censor=censor)

def tilt_truth(delta, T=5, n=2_000_000, seed=123):
    f = _simulate(n, T, np.random.default_rng(seed), factors=delta)
    return float(np.nanmean(f["Y"])), float(np.nanstd(f["Y"]) / np.sqrt(n))

def design(T=5, censor=False):
    d = dict(outcome="Y", treatment=[f"A{t}" for t in range(T)], baseline=["W"], time_varying=[[f"L{t}"] for t in range(T)])
    if censor:
        d["censoring"] = [f"C{t}" for t in range(T)]
    return d
