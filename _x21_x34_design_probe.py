"""Planning probe for the X34 fold into X21 (not evidence).

Exact-law quantities for the two indicator-reduction cells:
  regime  : law P (Benkeser et al. 2017), d(W) = 1{W1 > 0}, rate perturbation
            logit g1_n = logit g1 + c n^(-1/3) (2 d(W) - 1)(1 + W2), c = 2,
            so logit g_d moves by c n^(-1/3) (1 + W2) on every row.
  natural : law C l1 (discrete_law_mar tables), natural course E[Y] under MAR Delta,
            rate perturbation logit pi_n = logit pi + c n^(-1/3) (1 + A), c = 2.
For each n on a grid it prints the untargeted IPTW bias in SD units (sqrt(n) bias / sd), the
Theorem 1 curve SD, L2(Q_0 - Qr_0), and the detection probability of displacement >= 1.0 at
R = 800 (normal approximation, SE of the mean displacement = 1/sqrt(R)).
"""

from __future__ import annotations

import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm

GRID = (1_000, 2_000, 3_000, 4_000, 6_000, 8_000)
R = 800
C = 2.0
THRESHOLD = 1.0

# ---------------------------------------------------------------- law P, regime d(W) = 1{W1 > 0}
w1 = np.linspace(-2.0, 2.0, 400_001)[1:-1]
dw = 4.0 / 400_000
fw1 = 0.25


def law_p(w2: int):
    lg = -w1 + 2.0 * w1 * w2
    g1 = expit(lg)
    q1 = expit(0.2 + lg)
    q0 = g1
    d = (w1 > 0).astype(float)
    gd = np.where(d == 1, g1, 1.0 - g1)
    qd = np.where(d == 1, q1, q0)
    return lg, g1, gd, qd, d


branches = [law_p(0), law_p(1)]
psi_d = sum(0.5 * np.sum(qd * fw1 * dw) for (_, _, _, qd, _) in branches)

# Qr_d(v) = E(Y | A = d(W), g_d(W) = v): level-set average over W1 within each (W2, sign W1)
# branch, weighted by the density of W1 over |d g_d / d W1|.  g_d is monotone on each branch.
vgrid = np.linspace(0.12, 0.88, 2001)
num = np.zeros_like(vgrid)
den = np.zeros_like(vgrid)
for w2, (lg, g1, gd, qd, d) in zip((0, 1), branches):
    for mask in (w1 < 0, w1 > 0):
        x, v, q = w1[mask], gd[mask], qd[mask]
        order = np.argsort(v)
        x, v, q = x[order], v[order], q[order]
        dv = np.gradient(v, x)
        jac = 1.0 / np.abs(dv)
        inside = (vgrid >= v.min()) & (vgrid <= v.max())
        num[inside] += 0.5 * fw1 * np.interp(vgrid[inside], v, q * jac)
        den[inside] += 0.5 * fw1 * np.interp(vgrid[inside], v, jac)
ok = den > 0
qr_v = np.interp(vgrid, vgrid[ok], num[ok] / den[ok])

var_d = 0.0
l2_d = 0.0
for lg, g1, gd, qd, d in branches:
    qr = np.interp(gd, vgrid, qr_v)
    e2 = (qd * (1 - qd) + (qd - qr) ** 2) / gd + 2 * (qd - qr) * (qr - psi_d) + (qr - psi_d) ** 2
    var_d += 0.5 * np.sum(e2 * fw1 * dw)
    l2_d += 0.5 * np.sum((qd - qr) ** 2 * fw1 * dw)
sd_d = np.sqrt(var_d)


def regime_bias(n: int) -> float:
    shift = C * n ** (-1.0 / 3.0)
    total = 0.0
    for w2, (lg, g1, gd, qd, d) in zip((0, 1), branches):
        g1n = expit(lg + shift * (2 * d - 1) * (1 + w2))
        gdn = np.where(d == 1, g1n, 1.0 - g1n)
        total += 0.5 * np.sum(gd * qd / gdn * fw1 * dw)
    return total - psi_d


# ---------------------------------------------------------------- law C l1, natural course
P_W = np.array([0.50, 0.30, 0.20])
G1 = np.array([0.40, 0.60, 0.25])
G = np.column_stack([1 - G1, G1])
PI = np.array([[0.25, 0.30], [0.50, 0.60], [0.90, 0.80]])
Q = np.array([[0.40, 0.80], [0.20, 0.50], [0.60, 0.20]])
cell = P_W[:, None] * G
psi_nc = float(np.sum(cell * Q))
# pi is injective over the six cells, so Qr_0 = Q_0 and the curve is the EIF.
assert len(set(PI.ravel().tolist())) == 6
var_nc = float(np.sum(cell * ((Q * (1 - Q)) / PI + (Q - psi_nc) ** 2)))
sd_nc = np.sqrt(var_nc)
A = np.array([0.0, 1.0])[None, :]


def nc_bias(n: int) -> float:
    shift = C * n ** (-1.0 / 3.0)
    pin = expit(logit(PI) + shift * (1 + A))
    return float(np.sum(cell * PI * Q / pin)) - psi_nc


def detection(disp: float) -> float:
    return float(norm.sf((THRESHOLD - abs(disp)) * np.sqrt(R)))


print(f"regime d(W)=1{{W1>0}} on law P: psi_d={psi_d:.6f} sd={sd_d:.4f} L2(Q-Qr)={np.sqrt(l2_d):.4f}")
for n in GRID:
    b = regime_bias(n)
    disp = np.sqrt(n) * b / sd_d
    print(f"  n={n:5d} bias={b:+.5f} disp={disp:+.3f} P(detect)={detection(disp):.3f}")
print(f"natural course on law C l1: psi={psi_nc:.6f} sd={sd_nc:.4f} (Qr_0 = Q_0)")
for n in GRID:
    b = nc_bias(n)
    disp = np.sqrt(n) * b / sd_nc
    print(f"  n={n:5d} bias={b:+.5f} disp={disp:+.3f} P(detect)={detection(disp):.3f}")
