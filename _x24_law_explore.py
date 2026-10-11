"""X24: exact 1-D truths of the informative law, and the separation |ATE_I - ATE_C| over a grid."""

import numpy as np
from scipy import integrate
from scipy.special import expit
from scipy.stats import norm

SIZES = np.arange(2, 19)
S = (SIZES - 10.0) / np.sqrt(24.0)


def logistic_normal(c: float, sigma: float) -> float:
    f = lambda z: expit(c + sigma * z) * norm.pdf(z)
    value, _ = integrate.quad(f, -np.inf, np.inf, epsabs=1e-14, epsrel=1e-13, limit=400)
    return float(value)


def truths(delta: float, gamma: float, arm_w3: float = 8.0) -> tuple[float, float]:
    out = {}
    for a in (0, 1):
        sigma = np.sqrt(0.5**2 + 0.3**2 + (0.6 + arm_w3 * a) ** 2)
        m = np.array([logistic_normal(-0.4 + 0.8 * a + delta * s + gamma * a * s, sigma) for s in S])
        out[a] = (float(SIZES @ m / SIZES.sum()), float(m.mean()))
    ate_i = out[1][0] - out[0][0]
    ate_c = out[1][1] - out[0][1]
    return ate_i, ate_c


if __name__ == "__main__":
    print("clustered_dgp check (delta=gamma=0):", truths(0, 0))
    for delta in (0.5, 1.0, 2.0):
        for gamma in (-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2):
            i, c = truths(delta, gamma)
            print(delta, gamma, round(i, 5), round(c, 5), "diff", round(i - c, 5))
