"""Shared law for X159 probes: binary A, continuous or binary Y, known CATE.

tau(W) = b0 + b1*x1 + b2*cos(pi*x1) (cos term optional); propensity expit(0.4*x1 - 0.3*x2).
x1 ~ U(-1, 1), x2 ~ N(0,1), x3 binary, g in [0.2, 0.8] roughly.
"""
import numpy as np
import pandas as pd

def expit(z):
    return 1 / (1 + np.exp(-z))

def make(n, seed=0, beta=(1.0, 0.5), curve=0.0, binary=False, p_extra=0):
    rng = np.random.default_rng(seed)
    x1 = rng.uniform(-1, 1, n)
    x2 = rng.normal(size=n)
    x3 = rng.binomial(1, 0.5, n).astype(float)
    extra = {f"z{j}": rng.normal(size=n) for j in range(p_extra)}
    g = expit(0.4 * x1 - 0.3 * x2)
    a = rng.binomial(1, g)
    tau = beta[0] + beta[1] * x1 + curve * np.cos(np.pi * x1)
    if binary:
        q0 = expit(-0.5 + 0.5 * x2 + 0.3 * x3)
        # binary: use tau on the probability scale scaled small
        q1 = np.clip(q0 + 0.1 * tau, 0.01, 0.99)
        q0 = q0
        y = rng.binomial(1, np.where(a == 1, q1, q0)).astype(float)
        truth_tau = q1 - q0
    else:
        q0 = 0.5 * x2 + 0.3 * x3
        q1 = q0 + tau
        y = np.where(a == 1, q1, q0) + rng.normal(scale=1.0, size=n)
        truth_tau = tau
    frame = pd.DataFrame({"x1": x1, "x2": x2, "x3": x3, "A": a, "Y": y, **extra})
    return frame, dict(g=g, q0=q0, q1=q1, tau=truth_tau)

def blp(x, tau, cols):
    """Population-ish best linear projection of tau on design cols (sample version)."""
    X = np.column_stack(cols)
    return np.linalg.lstsq(X, tau, rcond=None)[0]
