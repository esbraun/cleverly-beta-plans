"""Fix-9 rev 3: point laws with a covariate-dependent support.

B (mtp-boundaries law B, node 1): W1 ~ N(0,1) truncated to [-2.5, 2.5], W2 ~ Bern(1/2),
  u = 6 + 2 W2, A | W ~ N(u - 1.6 + 0.4 W1, 1.2^2) truncated to [0, u].
U (continuous upper end): u = 7 + 0.8 W1, A | W ~ N(u - 1.6 + 0.4 W2, 1.2^2) truncated to [0, u].
Y = Q0(A, W) + N(0, 1), Q0 as in laws.py.  Policy p2: a + 1 on [0, u - 1), held on [u - 1, u]
(the boundary binds; Shift(1) capped at the row's own declared upper end).
Ratio r0(a) = g(a - 1)/g(a) 1{a >= 1} + 1{a >= u - 1} on [0, u].  Declared support [0, u(W)].
"""
import numpy as np
import pandas as pd
from scipy.stats import norm

SD, WB, DELTA = 1.2, 2.5, 1.0


def q0(a, w1, w2):
    a = np.asarray(a, float)
    return 0.5 * a - 0.1 * a**2 + w1 + 0.5 * w2 + 0.3 * a * w1


def upper(law, w1, w2):
    return 6.0 + 2.0 * np.asarray(w2, float) if law == "B" else 7.0 + 0.8 * np.asarray(w1, float)


def mean(law, w1, w2):
    u = upper(law, w1, w2)
    return u - 1.6 + 0.4 * (np.asarray(w1, float) if law == "B" else np.asarray(w2, float))


def _mass(mu, u):
    return norm.cdf((u - mu) / SD) - norm.cdf(-mu / SD)


def pdf(law, x, w1, w2):
    mu, u = mean(law, w1, w2), upper(law, w1, w2)
    x = np.asarray(x, float)
    inside = (x >= 0) & (x <= u)
    return np.where(inside, norm.pdf((x - mu) / SD) / (SD * _mass(mu, u)), 0.0)


def cdf(law, x, w1, w2):
    mu, u = mean(law, w1, w2), upper(law, w1, w2)
    x = np.clip(np.asarray(x, float), 0.0, u)
    return (norm.cdf((x - mu) / SD) - norm.cdf(-mu / SD)) / _mass(mu, u)


def draw(law, n, seed):
    rng = np.random.default_rng(seed)
    w1 = norm.ppf(rng.uniform(norm.cdf(-WB), norm.cdf(WB), n))
    w2 = rng.integers(0, 2, n).astype(float)
    mu, u = mean(law, w1, w2), upper(law, w1, w2)
    a = mu + SD * norm.ppf(rng.uniform(norm.cdf(-mu / SD), norm.cdf((u - mu) / SD)))
    y = q0(a, w1, w2) + rng.standard_normal(n)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y})


def assign(law, a, w1, w2):
    u = upper(law, w1, w2)
    return np.where(a < u - DELTA, a + DELTA, a)


def ratio_from(law, dens, a, w1, w2):
    u = upper(law, w1, w2)
    den = dens(a)
    num = dens(a - DELTA) * (a >= DELTA)
    out = np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0)
    return out + (a >= u - DELTA)


def r0(law, a, w1, w2):
    return ratio_from(law, lambda v: pdf(law, v, w1, w2), a, w1, w2)


def eif(law, frame, psi):
    w1, w2, a, y = (frame[k].to_numpy(float) for k in ("W1", "W2", "A", "Y"))
    return r0(law, a, w1, w2) * (y - q0(a, w1, w2)) + q0(assign(law, a, w1, w2), w1, w2) - psi


def truth(law, n=4_000_000, seed=99):
    f = draw(law, n, seed)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    psi = float(q0(assign(law, a, w1, w2), w1, w2).mean())
    return psi, float(eif(law, f, psi).std())


def bin_probs(law, edges, w1, w2, package=True):
    """Exact bin masses; with package=True, passed through the package's hazard clip
    [1e-12, 1 - 1e-12] and its log-space product, as an oracle hazard fitted through the package."""
    e = np.asarray(edges, float)
    F = cdf(law, e[None, :], np.asarray(w1)[:, None], np.asarray(w2)[:, None])
    F[:, 0] = 0.0; F[:, -1] = 1.0
    p = np.clip(np.diff(F, axis=1), 0.0, None)
    if not package:
        return p / p.sum(1, keepdims=True)
    below = np.cumsum(p, axis=1)[:, :-1] - p[:, :-1]
    surv = 1.0 - below
    h = np.divide(p[:, :-1], surv, out=np.ones_like(surv), where=surv > 1e-15)
    h = np.clip(h, 1e-12, 1 - 1e-12)
    ls = np.cumsum(np.log1p(-h), axis=1)
    lead = np.log(h); lead[:, 1:] += ls[:, :-1]
    return np.exp(np.column_stack([lead, ls[:, -1]]))
