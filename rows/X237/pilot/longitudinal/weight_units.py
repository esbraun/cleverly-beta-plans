"""Which effective size of a weighted regression bounds the loss? Exact in the errors, no simulation of outcomes.

One randomized arm, linear outcome with constant error variance, weights independent of everything. The estimate is the weighted targeted contrast; its influence
curve reads w_i H_i times the training residual. SE/SD is exact given the design. Two sizes: Kish B^-1 = (sum w)^2 / sum w^2, and A^-1 = sum w sum w^2 / sum w^3 <= Kish.
"""
import numpy as np

rng = np.random.default_rng(237)
LAWS = {
    "equal": lambda n: np.ones(n),
    "lognormal, Kish .8 n": lambda n: np.exp(np.sqrt(np.log(1.25)) * rng.normal(size=n)),
    "lognormal, Kish .5 n": lambda n: np.exp(np.sqrt(np.log(2.)) * rng.normal(size=n)),
    "5% weigh 10": lambda n: np.where(rng.random(n) < .05, 10., 1.),
    "5% weigh 5": lambda n: np.where(rng.random(n) < .05, 5., 1.),
}


def ratio(w, d):
    """SE/SD of the weighted difference of the arms, adjusted by one weighted regression on d covariates and the arm."""
    n = w.size
    A = rng.binomial(1, .5, n)
    X = np.column_stack([np.ones(n), A, rng.normal(size=(n, d))])
    M = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T)
    p1 = (w * A).sum() / w.sum()
    a = M[1]                                      # the adjusted contrast as a linear map of the errors
    H = w / w.sum() * (A / p1 - (1 - A) / (1 - p1))
    # E[residual_i^2] = 1 - 2 h_ii + sum_j h_ij^2, with h = X M
    h = np.einsum("ij,ji->i", X, M)
    second = np.einsum("ij,ij->i", X @ (M @ M.T), X)
    return np.sqrt((H**2 * (1 - 2 * h + second)).sum() / (a**2).sum())


for name, law in LAWS.items():
    for share in (.02, .1):
        w = law(4000)
        kish = w.sum() ** 2 / (w**2).sum()
        third = w.sum() * (w**2).sum() / (w**3).sum()
        d = max(1, int(share * kish))
        got = np.mean([ratio(law(4000), d) for _ in range(3)])
        print(f"{name:<22} d={d:<4} d/Kish {d / kish:.3f}  d/third {d / third:.3f}  SE/SD {got:.3f}  narrow (d=1) {np.mean([ratio(law(4000), 1) for _ in range(3)]):.3f}")
