"""Planning probe for X21 rev3.2 (not evidence): the PD law and perturbation redesign.

Law PD (rev3.2): law P's covariates and treatment mechanism (W1 ~ U(-2, 2), W2 ~ Bern(0.5),
logit g1 = -W1 + 2 W1 W2), with an effect-modified outcome

    logit Q(a, W) = -W1 + 2 W1 W2 + a (0.2 + KAPPA W1),   KAPPA = 1.

KAPPA = 0 is law P. Q(0, W) = g1(W) is unchanged.

Regimes in one fit: never = Static(0) (reference), d(W) = 1{W1 > 0} (S9), and the known
stochastic s(1 | W) = expit(W1) (S11). A step rule for s (rev3.1) is also reported.

Perturbations of the treatment learner (c n^(-1/3) = eps):
  directed : logit g1 + eps (2 d(W) - 1)(1 + W2)   (rev3/rev3.1 PD offset)
  scaled   : (1 + eps) logit g1                    (rev3.2 candidate)
For a binary treatment the scaled perturbation gives logit g_a,n = (1 + eps) logit g_a for both
arms, and so logit g_d,n = (1 + eps) logit g_d for every rule d: each key's perturbed mechanism
is a monotone function of its true mechanism. The directed offset is not, for the arm keys.

For n in {2,000, 3,000}, R = 800, it prints the truths, the separation of each regime truth from
the static arms and from the other regime in Monte Carlo SE units (MC SE = the larger curve SD of
the pair / sqrt(n R)), and per key: item 1 (untargeted displacement, detection probability) and
item 2 (targeted remainder at the population fixed point with the declared cubic basis, logistic
for indicator keys and least squares for the S11 arm keys, in SD units).
"""

from __future__ import annotations

import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm

R = 800
GRID = (2_000, 3_000)
KAPPA = 1.0

w1 = np.linspace(-2.0, 2.0, 200_001)[1:-1]
dw = 4.0 / 200_000
rows_w1 = np.concatenate([w1, w1])
rows_w2 = np.concatenate([np.zeros_like(w1), np.ones_like(w1)])
mass = np.full(rows_w1.size, 0.5 * 0.25 * dw)
mass /= mass.sum()
lg1 = -rows_w1 + 2.0 * rows_w1 * rows_w2
g1 = expit(lg1)
G = np.column_stack([1 - g1, g1])
Q = np.column_stack([g1, expit(lg1 + 0.2 + KAPPA * rows_w1)])
d = (rows_w1 > 0).astype(int)
idx = np.arange(rows_w1.size)
S_RULES = {
    "smooth": expit(rows_w1),
    "step": np.where(rows_w1 > 0, 0.7 + 0.2 * rows_w2, 0.3 - 0.2 * rows_w2),
}


def cubic(v):
    lv = logit(v)
    return np.column_stack([np.ones_like(lv), lv, lv**2, lv**3])


def fit_logistic(x, w, y):
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        p = expit(x @ beta)
        step = np.linalg.solve((x * (w * p * (1 - p))[:, None]).T @ x, x.T @ (w * (y - p)))
        beta += step
        if np.max(np.abs(step)) < 1e-13:
            break
    return expit(x @ beta)


def fit_ols(x, w, y):
    return x @ np.linalg.solve((x * w[:, None]).T @ x, x.T @ (w * y))


def targeted(g_true, target, g_start, fit):
    """Population loop: refit Qr on g (rows weighted by P(I = 1 | W)), tilt along Qr/g."""
    g = g_start.copy()
    for _ in range(300):
        h = fit(cubic(g), mass * g_true, target) / g
        if abs(float(np.sum(mass * h * (g_true - g)))) < 1e-13:
            break
        eps = 0.0
        for _ in range(100):
            gs = expit(logit(g) + eps * h)
            step = np.sum(mass * h * (g_true - gs)) / -np.sum(mass * h * h * gs * (1 - gs))
            eps -= step
            if abs(step) < 1e-15:
                break
        g = expit(logit(g) + eps * h)
    return g


def key_var(g0, mean, var, qr, psi):
    return (var + (mean - qr) ** 2) / g0 + 2 * (mean - qr) * (qr - psi) + (qr - psi) ** 2


def keys(s1):
    """Each key as (g_true columns, targets, fit, psi, curve SD)."""
    S = np.column_stack([1 - s1, s1])
    out = {}
    for name, arm in (("never", 0), ("always", 1)):
        psi = float(np.sum(mass * Q[:, arm]))
        qr = fit_logistic(cubic(G[:, arm]), mass * G[:, arm], Q[:, arm])
        sd = np.sqrt(np.sum(mass * key_var(G[:, arm], Q[:, arm], Q[:, arm] * (1 - Q[:, arm]), qr, psi)))
        out[name] = ([arm], [Q[:, arm]], fit_logistic, psi, float(sd))
    gd0, qd = G[idx, d], Q[idx, d]
    psi = float(np.sum(mass * qd))
    qr = fit_logistic(cubic(gd0), mass * gd0, qd)
    out["d"] = (["d"], [qd], fit_logistic, psi, float(np.sqrt(np.sum(mass * key_var(gd0, qd, qd * (1 - qd), qr, psi)))))
    psi = float(np.sum(mass * (S * Q).sum(axis=1)))
    qr = np.column_stack([fit_ols(cubic(G[:, a]), mass * G[:, a], S[:, a] * Q[:, a]) for a in (0, 1)])
    k = qr.sum(axis=1) - psi
    e2 = k**2
    for b in (0, 1):
        m = S[:, b] * Q[:, b]
        e2 = e2 + G[:, b] * (
            (S[:, b] ** 2 * Q[:, b] * (1 - Q[:, b]) + (m - qr[:, b]) ** 2) / G[:, b] ** 2
            + 2 * (m - qr[:, b]) / G[:, b] * k
        )
    out["s"] = ([0, 1], [S[:, 0] * Q[:, 0], S[:, 1] * Q[:, 1]], fit_ols, psi, float(np.sqrt(np.sum(mass * e2))))
    return out


def column(cols, which):
    return cols[idx, d] if which == "d" else cols[:, which]


def perturbed(kind, n):
    eps = 2.0 * n ** (-1.0 / 3.0)
    if kind == "directed":
        g1n = expit(lg1 + eps * (2 * d - 1) * (1 + rows_w2))
    else:
        g1n = expit((1.0 + eps) * lg1)
    return np.column_stack([1 - g1n, g1n])


for rule in ("smooth", "step"):
    ks = keys(S_RULES[rule])
    print(f"== s rule {rule}; truths " + ", ".join(f"{k}={v[3]:.6f}" for k, v in ks.items())
          + "; curve SDs " + ", ".join(f"{k}={v[4]:.4f}" for k, v in ks.items()))
    for n in GRID:
        sep = []
        for a, b in (("d", "never"), ("d", "always"), ("s", "never"), ("s", "always"), ("d", "s")):
            mcse = max(ks[a][4], ks[b][4]) / np.sqrt(n * R)
            sep.append(f"{a}-{b} {abs(ks[a][3] - ks[b][3]) / mcse:.0f}")
        print(f"  n={n}: separation in MC SE: " + ", ".join(sep))
        for kind in ("directed", "scaled"):
            Gn = perturbed(kind, n)
            parts = []
            for name in ("never", "d", "s"):
                which, targets, fit, psi, sd = ks[name]
                untargeted = sum(float(np.sum(mass * column(G, w) * t / column(Gn, w))) for w, t in zip(which, targets)) - psi
                tgt = sum(
                    float(np.sum(mass * column(G, w) * t / targeted(column(G, w), t, column(Gn, w), fit)))
                    for w, t in zip(which, targets)
                ) - psi
                disp = np.sqrt(n) * untargeted / sd
                parts.append(
                    f"{name}: disp {disp:+.2f} (P {norm.sf((1 - abs(disp)) * np.sqrt(R)):.3f}), "
                    f"rem {np.sqrt(n) * tgt / sd:+.3f} SD"
                )
            print(f"    {kind:8s} " + " | ".join(parts))
