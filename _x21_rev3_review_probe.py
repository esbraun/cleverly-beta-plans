"""Rev3 plan-review probe for X21 (not evidence).

1. PD: the undirected perturbation (1 + W2) on logit g1 -> untargeted displacement for the regime
   mean (the plan claims 0.53 at n = 3,000).
2. PD and CN: the design-test item 2 quantity -- the exact remainder psi(g*) - psi_0 at the
   population fixed point of the targeting loop, with Qr* the population limit of the declared
   cubic logistic basis on logit(g), at each grid n, in SD units.
3. PD Static(0) key under the regime-directed perturbation: untargeted displacement.
"""

from __future__ import annotations

import numpy as np
from scipy.special import expit, logit

C = 2.0
GRID = (1_000, 2_000, 3_000)

# ---------------------------------------------------------------- law P support (quadrature)
w1 = np.linspace(-2.0, 2.0, 200_001)[1:-1]
dw = 4.0 / 200_000
rows_w1 = np.concatenate([w1, w1])
rows_w2 = np.concatenate([np.zeros_like(w1), np.ones_like(w1)])
mass = np.full(rows_w1.size, 0.5 * 0.25 * dw)
mass /= mass.sum()
lg1 = -rows_w1 + 2.0 * rows_w1 * rows_w2
g1 = expit(lg1)
q1 = expit(0.2 + lg1)
q0 = g1
d = (rows_w1 > 0).astype(float)
g0d = np.where(d == 1, g1, 1.0 - g1)
qd = np.where(d == 1, q1, q0)


def cubic(v: np.ndarray) -> np.ndarray:
    lv = logit(v)
    return np.column_stack([np.ones_like(lv), lv, lv**2, lv**3])


def fit_logistic(x: np.ndarray, w: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Population logistic MLE: sum w (y - expit(x b)) x = 0, y a probability."""
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        p = expit(x @ beta)
        grad = x.T @ (w * (y - p))
        hess = (x * (w * p * (1 - p))[:, None]).T @ x
        step = np.linalg.solve(hess, grad)
        beta += step
        if np.max(np.abs(step)) < 1e-13:
            break
    return beta


def fixed_point(mass, g_true, q_true, g_start, *, rounds=200):
    """Population targeting loop: refit cubic Qr on g, tilt g along Qr/g, until the score is 0."""
    g = g_start.copy()
    eps_first = None
    for r in range(rounds):
        x = cubic(g)
        beta = fit_logistic(x, mass * g_true, q_true)
        qr = expit(x @ beta)
        h = qr / g
        score = float(np.sum(mass * h * (g_true - g)))
        if abs(score) < 1e-13:
            break
        eps = 0.0
        for _ in range(100):
            gs = expit(logit(g) + eps * h)
            f = np.sum(mass * h * (g_true - gs))
            fp = -np.sum(mass * h * h * gs * (1 - gs))
            step = f / fp
            eps -= step
            if abs(step) < 1e-15:
                break
        if eps_first is None:
            eps_first = eps
        g = expit(logit(g) + eps * h)
    return g, qr, eps_first, r


def psi_of(mass, g_true, q_true, g):
    return float(np.sum(mass * g_true * q_true / g))


psi_d = float(np.sum(mass * qd))
# Theorem-1 curve SD at the truth with the exact Qr_0 is in the planning probe (0.838); here the
# SD of the curve with the cubic Qr limit at g_0:
x0 = cubic(g0d)
qr0 = expit(x0 @ fit_logistic(x0, mass * g0d, qd))
# exact variance of B Y/g - psi - (Qr/g)(B - g) at g = g0:
#   E[(BY/g - Qr B/g + Qr - psi)^2] = E[ g0 E((Y - Qr)^2|..)/g0^2 ] + E[(Qr - psi)^2] + cross
e_y_minus = qd * (1 - qd) + (qd - qr0) ** 2
var = np.sum(mass * (e_y_minus / g0d + 2 * (qd - qr0) * (qr0 - psi_d) + (qr0 - psi_d) ** 2))
sd_d = float(np.sqrt(var))
l2_basis = float(np.sqrt(np.sum(mass * g0d * (qd - qr0) ** 2) / np.sum(mass * g0d)))
print(f"PD psi_d={psi_d:.6f} curve SD (cubic Qr limit)={sd_d:.4f} basis L2 err (B=1 rows)={l2_basis:.4f}")

for n in GRID:
    shift = C * n ** (-1.0 / 3.0)
    # undirected: logit g1 + shift (1 + W2) on every row
    g1u = expit(lg1 + shift * (1 + rows_w2))
    gdu = np.where(d == 1, g1u, 1 - g1u)
    bias_u = psi_of(mass, g0d, qd, gdu) - psi_d
    # directed: logit g_d + shift (1 + W2)
    gdn = expit(logit(g0d) + shift * (1 + rows_w2))
    bias_n = psi_of(mass, g0d, qd, gdn) - psi_d
    gstar, qr, eps1, r = fixed_point(mass, g0d, qd, gdn)
    rem = psi_of(mass, g0d, qd, gstar) - psi_d
    # Static(0) key under the directed regime perturbation: logit g1 moves shift (2d-1)(1+W2)
    g1n = expit(lg1 + shift * (2 * d - 1) * (1 + rows_w2))
    g0n = 1 - g1n
    g00 = 1 - g1
    psi_0 = float(np.sum(mass * q0))
    bias_s0 = psi_of(mass, g00, q0, g0n) - psi_0
    print(
        f"  n={n:5d} undirected disp={np.sqrt(n) * bias_u / sd_d:+.3f}  "
        f"directed disp={np.sqrt(n) * bias_n / sd_d:+.3f}  eps1={eps1:+.4f} rounds={r} "
        f"targeted remainder={rem:+.6f} ({np.sqrt(n) * rem / sd_d:+.4f} SD)  "
        f"Static(0) untargeted bias={bias_s0:+.5f}"
    )

# ---------------------------------------------------------------- law C l1, natural course
P_W = np.array([0.50, 0.30, 0.20])
G1 = np.array([0.40, 0.60, 0.25])
G = np.column_stack([1 - G1, G1])
PI = np.array([[0.25, 0.30], [0.50, 0.60], [0.90, 0.80]])
Q = np.array([[0.40, 0.80], [0.20, 0.50], [0.60, 0.20]])
cell = (P_W[:, None] * G).ravel()
pi0 = PI.ravel()
q = Q.ravel()
a = np.tile([0.0, 1.0], 3)
psi_nc = float(np.sum(cell * q))
x0 = cubic(pi0)
qr0 = expit(x0 @ fit_logistic(x0, cell * pi0, q))
var = np.sum(cell * ((q * (1 - q) + (q - qr0) ** 2) / pi0 + 2 * (q - qr0) * (qr0 - psi_nc) + (qr0 - psi_nc) ** 2))
sd_nc = float(np.sqrt(var))
var_eif = np.sum(cell * (q * (1 - q) / pi0 + (q - psi_nc) ** 2))
l2 = float(np.sqrt(np.sum(cell * pi0 * (q - qr0) ** 2) / np.sum(cell * pi0)))
print(
    f"CN psi={psi_nc:.6f} EIF SD={np.sqrt(var_eif):.4f} curve SD (cubic Qr limit)={sd_nc:.4f} "
    f"basis L2 err={l2:.4f}"
)
for n in GRID:
    shift = C * n ** (-1.0 / 3.0)
    pin = expit(logit(pi0) + shift * (1 + a))
    bias_n = psi_of(cell, pi0, q, pin) - psi_nc
    pstar, qr, eps1, r = fixed_point(cell, pi0, q, pin)
    rem = psi_of(cell, pi0, q, pstar) - psi_nc
    print(
        f"  n={n:5d} untargeted disp={np.sqrt(n) * bias_n / sd_nc:+.3f} eps1={eps1:+.4f} "
        f"rounds={r} targeted remainder={rem:+.6f} ({np.sqrt(n) * rem / sd_nc:+.4f} SD)"
    )


# ---------------------------------------------------------------- remedies for CN
def poly(deg):
    def basis(v):
        lv = logit(v)
        return np.column_stack([lv**k for k in range(deg + 1)])
    return basis


print("CN with a degree-5 logistic basis on logit(pi) (saturated on six values):")
cubic_saved = cubic
cubic = poly(5)  # noqa: F811 -- fixed_point reads the module-level basis
for n in GRID:
    shift = C * n ** (-1.0 / 3.0)
    pin = expit(logit(pi0) + shift * (1 + a))
    pstar, qr, eps1, r = fixed_point(cell, pi0, q, pin)
    rem = psi_of(cell, pi0, q, pstar) - psi_nc
    print(f"  n={n:5d} eps1={eps1:+.4f} rounds={r} remainder={rem:+.3e} ({np.sqrt(n) * rem / np.sqrt(var_eif):+.5f} SD)")
cubic = cubic_saved

# Q16 option (quadratic basis: saturated on three values): law C l1 with d(W) = 1{W != 0}, outcome missing, composite g_d = g(d|W) pi(d, W)
dW = np.array([0, 1, 1])
gd_c = np.array([G[w, dW[w]] * PI[w, dW[w]] for w in range(3)])
qd_c = np.array([Q[w, dW[w]] for w in range(3)])
psi_c = float(np.sum(P_W * qd_c))
print(f"Q16 option (C l1, d(W)=1{{W!=0}}): psi={psi_c:.6f} composite g_d={gd_c.round(4).tolist()}")
for n in GRID:
    shift = C * n ** (-1.0 / 3.0)
    gn = expit(logit(gd_c) + shift)
    b = psi_of(P_W, gd_c, qd_c, gn) - psi_c
    var_c = np.sum(P_W * (qd_c * (1 - qd_c) / gd_c + (qd_c - psi_c) ** 2))
    cubic = poly(2)
    gs, qr, eps1, r = fixed_point(P_W, gd_c, qd_c, gn)
    cubic = cubic_saved
    rem = psi_of(P_W, gd_c, qd_c, gs) - psi_c
    print(
        f"  n={n:5d} untargeted disp={np.sqrt(n) * b / np.sqrt(var_c):+.3f} eps1={eps1:+.4f} "
        f"remainder={rem:+.3e} ({np.sqrt(n) * rem / np.sqrt(var_c):+.5f} SD)"
    )
