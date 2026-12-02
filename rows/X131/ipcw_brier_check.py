"""IPCW Brier score at time t: marginal Kaplan-Meier weights against covariate-dependent weights.

Event time T ~ Exp(exp(x)), censoring C ~ Exp(c0 exp(b x)), x ~ N(0,1): C and T are independent
given x and dependent marginally. The forecast S_hat is deliberately miscalibrated so the target
(full-data Brier score) is not the minimum.
"""

import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(7)
t0 = 0.6


def km_censoring(obs, delta):
    """Kaplan-Meier of the censoring distribution G(u) = P(C > u), as a step function."""
    order = np.argsort(obs)
    o, d = obs[order], delta[order]
    n = len(o)
    at_risk = n - np.arange(n)
    cens = (d == 0).astype(float)
    surv = np.cumprod(1.0 - cens / at_risk)

    def G(u, left=False):
        u = np.atleast_1d(u)
        side = "left" if left else "right"
        idx = np.searchsorted(o, u, side=side) - 1
        out = np.where(idx >= 0, surv[np.clip(idx, 0, n - 1)], 1.0)
        return out

    return G


def run(n, b, reps=300):
    res = {"full": [], "km": [], "true_G": [], "cond_G": []}
    for _ in range(reps):
        x = rng.normal(size=n)
        lam = np.exp(x)
        T = rng.exponential(1 / lam)
        rate_c = 0.6 * np.exp(b * x)
        C = rng.exponential(1 / rate_c)
        obs = np.minimum(T, C)
        delta = (T <= C).astype(int)
        s_hat = np.exp(-lam * t0) ** 1.4  # miscalibrated survival forecast at t0
        full = np.mean(((T > t0) - s_hat) ** 2)

        def ipcw(Gt, Gtm):
            w = (1 - (obs > t0)) * delta / Gtm + (obs > t0) / Gt
            return np.mean(w * ((obs > t0) - s_hat) ** 2)

        G = km_censoring(obs, delta)
        km = ipcw(G(np.full(n, t0)), G(obs, left=True))
        Gt_true = np.exp(-rate_c * t0)
        Gm_true = np.exp(-rate_c * obs)
        tr = ipcw(Gt_true, Gm_true)

        # working model: exponential censoring with log-rate linear in x, fitted by maximum likelihood
        def nll(par):
            r = np.exp(par[0] + par[1] * x)
            return -np.sum((1 - delta) * np.log(r) - r * obs)

        fit = minimize(nll, np.zeros(2), method="BFGS").x
        r_hat = np.exp(fit[0] + fit[1] * x)
        cond = ipcw(np.exp(-r_hat * t0), np.exp(-r_hat * obs))
        for k, v in zip(res, [full, km, tr, cond]):
            res[k].append(v)
    return {k: float(np.mean(v)) for k, v in res.items()}


for b in [0.0, 1.0]:
    print("censoring log-rate slope b =", b, "n = 2000")
    out = run(2000, b)
    print({k: round(v, 4) for k, v in out.items()})
