"""How close R's glm.fit stopping rule leaves a logistic fit to its exact MLE.

Mimics stats::glm.fit for a binomial/quasibinomial family: mustart = (w y + 0.5)/(w + 1),
IRLS steps, and the stop rule |dev - devold| / (|dev| + 0.1) < epsilon with epsilon = 1e-8
(glm.control default; ltmle.glm passes only maxit = 100). Reports the largest gap, over data
sets, between the mean prediction at that stop and at a fully converged Newton fit.
"""

from __future__ import annotations

import numpy as np


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def deviance(y, mu, w):
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(y > 0, y * np.log(y / mu), 0.0)
        b = np.where(y < 1, (1 - y) * np.log((1 - y) / (1 - mu)), 0.0)
    return 2 * np.sum(w * (a + b))


def r_glm(X, y, w, eps=1e-8, maxit=100):
    mu = (w * y + 0.5) / (w + 1)
    eta = np.log(mu / (1 - mu))
    devold = deviance(y, mu, w)
    beta = None
    for it in range(maxit):
        varmu = mu * (1 - mu)
        z = eta + (y - mu) / varmu
        wt = w * varmu
        beta = np.linalg.solve((X * wt[:, None]).T @ X, (X * wt[:, None]).T @ z)
        eta = X @ beta
        mu = expit(eta)
        dev = deviance(y, mu, w)
        if abs(dev - devold) / (abs(dev) + 0.1) < eps:
            return beta, it + 1
        devold = dev
    return beta, maxit


def newton(X, y, w):
    beta = np.zeros(X.shape[1])
    for _ in range(200):
        mu = expit(X @ beta)
        step = np.linalg.solve((X * (w * mu * (1 - mu))[:, None]).T @ X, X.T @ (w * (y - mu)))
        beta += step
        if np.max(np.abs(step)) < 1e-15:
            break
    return beta


rng = np.random.default_rng(3)
gaps = []
for rep in range(300):
    n = int(rng.choice([150, 300, 600]))
    X = np.column_stack([np.ones(n), rng.normal(size=(n, 3))])
    truth = np.array([0.2, 0.8, -0.6, 0.4])
    frac = rep % 2 == 0
    p = expit(X @ truth)
    y = p * rng.uniform(0.8, 1.0, n) if frac else rng.binomial(1, p).astype(float)
    w = np.ones(n)
    b_r, its = r_glm(X, y, w)
    b_n = newton(X, y, w)
    gaps.append(abs(expit(X @ b_r).mean() - expit(X @ b_n).mean()))
gaps = np.array(gaps)
print(f"reps={gaps.size} max gap {gaps.max():.2e} median {np.median(gaps):.2e} "
      f"share > 1e-8: {(gaps > 1e-8).mean():.2f} share > 1e-6: {(gaps > 1e-6).mean():.2f}")
