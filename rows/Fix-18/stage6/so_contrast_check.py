"""Monte Carlo check of the one-step variance matrix of plan rev 2, section 3 (no cleverly import).

Dose A | H ~ N(H, 1) truncated to [-3 + H, 3 + H]; plans: natural (r = 1), up1 (+0.4), up2 (+0.8),
each held at its own dose where the move would leave the support, so every ratio is bounded.
Residuals e_j = s_j(A, H) z_j with (z_1, z_2, z_3) correlated standard normals, so
S_jk(a, h) = s_j s_k rho_jk.  Fitted ratios r^0.8 (renormalized within plan); fitted S = c * S.
Prints, per pair (j, k): truth E[r_j r_k S_jk], plug-in, one-step, and the analytic remainder.
"""
import numpy as np
from scipy.stats import norm

rng = np.random.default_rng(7)
n = 4_000_000
h = rng.normal(size=n)
u = rng.uniform(norm.cdf(-3), norm.cdf(3), n)
a = h + norm.ppf(u)
SHIFT = [0.0, 0.4, 0.8]


def dens(x, h):
    return norm.pdf(x - h) * (np.abs(x - h) <= 3)


def move(x, h, d):
    return np.where(x + d - h > 3, x, x + d)


def ratio(x, h, d):
    if d == 0:
        return np.ones_like(x)
    moved = dens(x - d, h) * (x - h <= 3)
    held = (x + d - h > 3)
    return moved / dens(x, h) + held


def fitted(x, h, d):
    if d == 0:
        return np.ones_like(x)  # the route's natural ratio is exactly one
    return ratio(x, h, d) ** 0.8 * NORM[d]


NORM = {d: 1.0 / np.mean(ratio(a, h, d) ** 0.8) for d in SHIFT if d}
SCALE = [lambda x, h: 0.5 + 0.2 * np.abs(x - h), lambda x, h: 0.6 + 0.1 * (x - h) ** 2,
         lambda x, h: 0.4 + 0.3 * np.abs(h)]
RHO = np.array([[1.0, 0.6, 0.3], [0.6, 1.0, 0.5], [0.3, 0.5, 1.0]])
z = rng.multivariate_normal(np.zeros(3), RHO, n)
e = [SCALE[j](a, h) * z[:, j] for j in range(3)]


def S(j, k, x, h):
    return SCALE[j](x, h) * SCALE[k](x, h) * RHO[j, k]


def table(c):
    truth, plug, one, rem = (np.zeros((3, 3)) for _ in range(4))
    for j in range(3):
        for k in range(3):
            rj, rk = ratio(a, h, SHIFT[j]), ratio(a, h, SHIFT[k])
            fj, fk = fitted(a, h, SHIFT[j]), fitted(a, h, SHIFT[k])
            s_hat = lambda x: c * S(j, k, x, h)  # noqa: E731
            aj, ak = move(a, h, SHIFT[j]), move(a, h, SHIFT[k])
            truth[j, k] = np.mean(rj * rk * S(j, k, a, h))
            plug[j, k] = np.mean(fj * fk * e[j] * e[k])
            both = np.mean(fj * fk * s_hat(a))
            one[j, k] = (plug[j, k]
                         + np.mean(fitted(aj, h, SHIFT[k]) * s_hat(aj)) - both
                         + np.mean(fitted(ak, h, SHIFT[j]) * s_hat(ak)) - both)
            gap = S(j, k, a, h) * (1 - c)
            rem[j, k] = (np.mean((rj - fj) * (rk - fk) * S(j, k, a, h))
                         + np.mean(fk * (rj - fj) * gap) + np.mean(fj * (rk - fk) * gap))
    return truth, plug, one, rem


for c in (1.0, 0.5):
    truth, plug, one, rem = table(c)
    print(f"fitted S = {c} S")
    for name, lam in (("level up1", [0, 1, 0]), ("up1 - natural", [-1, 1, 0]),
                      ("up2 - up1", [0, -1, 1]), ("up2 - natural", [-1, 0, 1])):
        lam = np.array(lam, float)
        q = lambda m: float(lam @ m @ lam)  # noqa: E731
        print(f"  {name:14s} truth {q(truth):.4f}  plug-in/truth {q(plug) / q(truth):.3f}  "
              f"one-step/truth {q(one) / q(truth):.3f}  truth - one-step {q(truth) - q(one):+.4f}  "
              f"analytic remainder {q(rem):+.4f}")
