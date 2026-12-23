"""Which weighted count of events bounds the loss of a logistic regression? Linearized, exact in the errors, no simulation of outcomes.

One randomized arm, no effect, risk p_i, v = p (1 - p), weights w that may follow the risk. The fit solves X' w (y - p) = 0. The targeted contrast is linear in the errors.
Sizes, each times four: `plan2` = sum(w p) sum w / sum w^2 (revision 2), `third` = sum(w p) sum(w^2 p) / sum(w^3 p) (review 2), `kish` = sum(w p)^2 / sum(w^2 p).
SE/SD is averaged over 6 designs of 4,000 rows; `narrow` has one covariate.
"""
import numpy as np
from scipy.special import expit

rng = np.random.default_rng(238)
N = 4000


def even(d):
    return rng.normal(size=(N, d)), np.full(N, .05), np.ones(N)


def uneven(d):
    W = rng.normal(size=(N, d))
    return W, expit(-5 + 2.5 * W.sum(1) / np.sqrt(d)), np.ones(N)


def stratum(weight, high, low, share=.05):
    def law(d):
        s = rng.random(N) < share
        return np.column_stack([s, rng.normal(size=(N, d - 1))]), np.where(s, high, low), np.where(s, weight, 1.)
    return law


def lognormal(d):
    W = rng.normal(size=(N, d))
    return W, expit(-3.5 + W.sum(1) / np.sqrt(d)), np.exp(.6 * W.sum(1) / np.sqrt(d) + .3 * rng.normal(size=N))


LAWS = {"even risk, no weights": even, "uneven risk, no weights": uneven, "stratum weight 5, risk .6/.01": stratum(5., .6, .01), "stratum weight 20, risk .3/.01": stratum(20., .3, .01),
        "stratum weight .2, risk .3/.01": stratum(.2, .3, .01, .2), "lognormal weight follows risk": lognormal}


def one(law, d):
    W, p, w = law(d)
    v = p * (1 - p)
    A = rng.binomial(1, .5, N)
    X = np.column_stack([np.ones(N), A, W])
    B = np.linalg.solve((X * (w * v)[:, None]).T @ X, (X * w[:, None]).T)            # b = B e
    p1 = (w * A).sum() / w.sum()
    H = A / p1 - (1 - A) / (1 - p1)
    score = w * H / w.sum()
    plug = (w * v).sum() / w.sum() * B[1]                                            # d of the mean difference is v b_A at no effect
    a = score + plug - (score * v) @ X @ B
    hat = X @ B * v[:, None]
    res = v * (1 - 2 * np.diag(hat)) + (hat**2) @ v
    y = p
    sizes = ((w * y).sum() * w.sum() / (w**2).sum(), (w * y).sum() * (w**2 * y).sum() / (w**3 * y).sum(), (w * y).sum() ** 2 / (w**2 * y).sum())
    return np.array([(score**2 * res).sum(), (a**2 * v).sum(), *sizes, w.sum() ** 2 / (w**2).sum(), (w * v).sum() ** 2 / ((w * v) ** 2).sum()])


for name, law in LAWS.items():
    d = 10
    g = np.mean([one(law, d) for _ in range(6)], 0)
    q = np.mean([one(law, 1) for _ in range(6)], 0)
    print(f"{name:<32} d={d} 1-SE/SD {1 - np.sqrt(g[0] / g[1]):+.3f} (narrow {1 - np.sqrt(q[0] / q[1]):+.3f}) | d/Kish(w v) {d / g[6]:.3f} | d/rows {d / g[5]:.3f} | d/4E: plan2 {d / 4 / g[2]:.3f} third {d / 4 / g[3]:.3f} kish {d / 4 / g[4]:.3f}")
