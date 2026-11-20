import numpy as np
from scipy.special import expit, softmax

def data(n, p, K, seed=20261114):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, max(p, 4)))[:, :p]
    if K == 2:
        t = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    else:
        eta = np.column_stack([np.zeros(n), 0.3 * w[:, 0], -0.3 * w[:, 1] + 0.2 * w[:, 2]])
        pr = softmax(eta, axis=1); u = rng.random(n)
        t = (u[:, None] > np.cumsum(pr, axis=1)).sum(axis=1)
    return w, t

