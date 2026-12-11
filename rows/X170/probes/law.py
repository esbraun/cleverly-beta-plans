"""X170 shared law: two-cause exponential competing risks with a closed-form truth.

Cause-specific hazards lambda_j(x, a) = exp(b_j0 + b_j' x + c_j a), independent exponential
censoring exp(k0 + k' x). Given (x, a): F_j(t) = lambda_j / Lambda (1 - exp(-Lambda t)),
RMTL_j(tau) = lambda_j / Lambda * (tau - (1 - exp(-Lambda tau)) / Lambda).
Treatment logit(pi) = 0.4 x1 - 0.3 x2. Truth is the mean over 2e6 draws of x.
"""
import numpy as np
import pandas as pd

B = {1: (-1.5, np.array([0.5, 0.3]), -1.0), 2: (-2.0, np.array([-0.5, 0.2]), -0.5)}
K = (-1.9, np.array([0.2, 0.0]))


def rates(x, a):
    lam = {j: np.exp(b0 + x[:, :2] @ b + c * a) for j, (b0, b, c) in B.items()}
    return lam


def draw(n, p=2, seed=0, causes=2, censor_scale=1.0, times_round=None):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, max(p, 2)))
    a = rng.binomial(1, 1 / (1 + np.exp(-(0.4 * x[:, 0] - 0.3 * x[:, 1]))))
    lam = rates(x, a)
    if causes == 1:
        lam = {1: lam[1]}
    tot = sum(lam.values())
    t = rng.exponential(1 / tot)
    u = rng.uniform(size=n)
    cause = np.ones(n, dtype=int)
    if causes == 2:
        cause = np.where(u < lam[1] / tot, 1, 2)
    c = rng.exponential(censor_scale / np.exp(K[0] + x[:, :2] @ K[1]))
    time = np.minimum(t, c)
    if times_round is not None:
        time = np.maximum(np.round(time, times_round), 10.0 ** -times_round)
    frame = pd.DataFrame({"time": time, "event": np.where(t <= c, cause, 0), "A": a})
    for k in range(x.shape[1]):
        frame[f"x{k + 1}"] = x[:, k]
    return frame


def truth(horizons, taus=(), causes=2, m=2_000_000, seed=99):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(m, 2))
    out = {}
    for a in (0, 1):
        lam = rates(x, np.full(m, a))
        if causes == 1:
            lam = {1: lam[1]}
        tot = sum(lam.values())
        for j, l in lam.items():
            for t in horizons:
                out[("risk", a, j, t)] = float(np.mean(l / tot * (1 - np.exp(-tot * t))))
            for tau in taus:
                out[("rmtl", a, j, tau)] = float(
                    np.mean(l / tot * (tau - (1 - np.exp(-tot * tau)) / tot))
                )
    return out
