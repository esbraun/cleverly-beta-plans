"""Planning probe for X21 rev3.1 (not evidence).

Exact-law item-1 quantities (untargeted displacement and detection probability at R = 800) for the
rev3.1 cells, at n in {2,000, 3,000} (the rev3.1 grid), with c = 2:

  PD-undirected : law P, d(W) = 1{W1 > 0}, logit g1 + c n^(-1/3) (1 + W2)  (finding 9 record)
  PD-stochastic : law P, known s(1 | W) = 0.7 + 0.2 W2 if W1 > 0 else 0.3 - 0.2 W2, as arm keys with
                  outcome
                  s(a | W) Y, under the PD regime-directed offset c n^(-1/3) (2 d(W) - 1)(1 + W2)
  CN ey0 key    : law C l1, composite Delta 1{A = 0}, under the CN offset c n^(-1/3) (1 + A) on
                  logit pi; plus the par and paf truths
  RM (Q16)      : law C l1, d(W) = 1{W != 0}, in sample, outcome missing. Offset on the
                  treatment factor, c n^(-1/3) (2 d(W) - 1) on logit g1, so the composite moves
                  through g(d | W) only. Also the stochastic regime s(1 | W) = (0.2, 0.8, 0.8)
                  on the same fit, as arm composite keys with outcome s(a | W) Y.
Curve SDs are at the saturated (exact) reduced regression on the finite laws, and at the exact
two-point level-set Qr on law P.
"""

from __future__ import annotations

import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm

GRID = (2_000, 3_000)
R = 800
C = 2.0


def detect(disp: float) -> float:
    return float(norm.sf((1.0 - abs(disp)) * np.sqrt(R)))


# ------------------------------------------------------------------ law P
w1 = np.linspace(-2.0, 2.0, 400_001)[1:-1]
dw = 4.0 / 400_000
f = 0.25 * dw  # density x width per node, per W2 value (times 0.5 below)


def p_rows():
    for w2 in (0, 1):
        lg = -w1 + 2.0 * w1 * w2
        g1 = expit(lg)
        q = np.column_stack([g1, expit(0.2 + lg)])  # Q(0, W), Q(1, W)
        g = np.column_stack([1 - g1, g1])
        d = (w1 > 0).astype(int)
        yield w2, lg, g, q, d


# undirected PD (finding 9): regime d key
psi_d = sum(0.5 * np.sum(q[np.arange(len(d)), d] * f) for _, _, g, q, d in p_rows())
sd_d = 0.8381  # rev3 probe and review probe
print("PD undirected offset (1 + W2), d key:")
for n in (1_000, 2_000, 3_000):
    s = C * n ** (-1 / 3)
    tot = 0.0
    for w2, lg, g, q, d in p_rows():
        g1n = expit(lg + s * (1 + w2))
        gdn = np.where(d == 1, g1n, 1 - g1n)
        gd0 = g[np.arange(len(d)), d]
        tot += 0.5 * np.sum(gd0 * q[np.arange(len(d)), d] / gdn * f)
    print(f"  n={n:5d} displacement={np.sqrt(n) * (tot - psi_d) / sd_d:+.3f}")

# stochastic regime on PD
def s_of(w, w2):
    s1 = np.where(w > 0, 0.7 + 0.2 * w2, 0.3 - 0.2 * w2)
    return np.column_stack([1 - s1, s1])


psi_s = 0.0
for w2_, _l, g, q, d in p_rows():
    psi_s += 0.5 * np.sum((s_of(w1, w2_) * q).sum(axis=1) * f)

# Qr'_a(v) = E(s_a Y | A = a, g_a = v). On law P each g_a value has two W points with
# |d logit g / d W1| = 1 on both and equal W1 density, so Qr' is their average: the points are
# W1 = x (W2 = 1) and W1 = -x (W2 = 0) for the same logit value x.
sw = s_of(w1, 1)
sw_neg = s_of(-w1, 0)
lg1 = w1  # W2 = 1 branch: logit g1 = W1 ; W2 = 0 branch at -W1 gives the same logit
q1_b1 = np.column_stack([expit(lg1), expit(0.2 + lg1)])  # W2 = 1 at W1
q_b0 = np.column_stack([expit(lg1), expit(0.2 + lg1)])  # W2 = 0 at -W1: lg = W1 too
qr_prime = 0.5 * (sw * q1_b1 + sw_neg * q_b0)  # indexed by node of the W2 = 1 branch


def qr_at(w2):
    # map rows of branch w2 to the W2 = 1 node with the same logit g1
    return qr_prime if w2 == 1 else qr_prime[::-1]


var_s = 0.0
for w2, lg, g, q, d in p_rows():
    s = s_of(w1, w2)
    qr = qr_at(w2)
    k = qr.sum(axis=1) - psi_s
    e2 = 0.0
    for b in (0, 1):
        m = s[:, b] * q[:, b]
        e2 = e2 + g[:, b] * (
            (s[:, b] ** 2 * q[:, b] * (1 - q[:, b]) + (m - qr[:, b]) ** 2) / g[:, b] ** 2
            + 2 * (m - qr[:, b]) / g[:, b] * k
        )
    e2 = e2 + k**2
    var_s += 0.5 * np.sum(e2 * f)
sd_s = np.sqrt(var_s)
print(f"PD stochastic s(1|W)=0.7+0.2W2 / 0.3-0.2W2: psi={psi_s:.6f} (psi_d={psi_d:.6f}) curve SD={sd_s:.4f}")
for n in GRID:
    sh = C * n ** (-1 / 3)
    tot = 0.0
    for w2, lg, g, q, d in p_rows():
        g1n = expit(lg + sh * (2 * d - 1) * (1 + w2))
        gn = np.column_stack([1 - g1n, g1n])
        tot += 0.5 * np.sum((s_of(w1, w2) * g * q / gn).sum(axis=1) * f)
    disp = np.sqrt(n) * (tot - psi_s) / sd_s
    print(f"  n={n:5d} bias={tot - psi_s:+.5f} displacement={disp:+.3f} P(detect)={detect(disp):.3f}")

# ------------------------------------------------------------------ law C l1
P_W = np.array([0.50, 0.30, 0.20])
G1 = np.array([0.40, 0.60, 0.25])
G = np.column_stack([1 - G1, G1])
PI = np.array([[0.25, 0.30], [0.50, 0.60], [0.90, 0.80]])
Q = np.array([[0.40, 0.80], [0.20, 0.50], [0.60, 0.20]])
psi_nc = float(np.sum(P_W[:, None] * G * Q))
ey0 = float(np.sum(P_W * Q[:, 0]))
print(f"CN truths: ey_obs={psi_nc:.6f} ey0={ey0:.6f} par={psi_nc - ey0:.6f} paf={(psi_nc - ey0) / psi_nc:.6f}")
gc0 = G[:, 0] * PI[:, 0]
sd0 = np.sqrt(np.sum(P_W * (Q[:, 0] * (1 - Q[:, 0]) / gc0 + (Q[:, 0] - ey0) ** 2)))
print(f"CN ey0 composite key: values={gc0.round(4).tolist()} curve SD={sd0:.4f}")
for n in GRID:
    sh = C * n ** (-1 / 3)
    pin0 = expit(logit(PI[:, 0]) + sh * 1.0)
    bias = float(np.sum(P_W * gc0 * Q[:, 0] / (G[:, 0] * pin0))) - ey0
    disp = np.sqrt(n) * bias / sd0
    print(f"  n={n:5d} ey0 bias={bias:+.5f} displacement={disp:+.3f}")

# RM: regime d(W) = 1{W != 0} with missing outcome, offset on the treatment factor
d = np.array([0, 1, 1])
idx = np.arange(3)
gd = G[idx, d]
pid = PI[idx, d]
qd = Q[idx, d]
gc = gd * pid
psi_rm = float(np.sum(P_W * qd))
assert len(set(gc.round(12).tolist())) == 3
sd_rm = np.sqrt(np.sum(P_W * (qd * (1 - qd) / gc + (qd - psi_rm) ** 2)))
print(f"RM regime d=1{{W!=0}}: psi={psi_rm:.6f} composite g_d={gc.round(4).tolist()} curve SD={sd_rm:.4f}")
for n in GRID:
    sh = C * n ** (-1 / 3)
    g1n = expit(logit(G1) + sh * (2 * d - 1))
    gdn = np.where(d == 1, g1n, 1 - g1n)
    bias = float(np.sum(P_W * gd * qd / gdn)) - psi_rm
    disp = np.sqrt(n) * bias / sd_rm
    print(f"  n={n:5d} bias={bias:+.5f} displacement={disp:+.3f} P(detect)={detect(disp):.3f}")

# RM stochastic regime s(1 | W) = (0.2, 0.8, 0.8) on the same fit, arm composite keys
S = np.column_stack([[0.8, 0.2, 0.2], [0.2, 0.8, 0.8]])
psi_rs = float(np.sum(P_W[:, None] * S * Q))
gcomp = G * PI
assert len(set(gcomp[:, 0].round(12))) == 3 and len(set(gcomp[:, 1].round(12))) == 3
k = 0.0
var = 0.0
for w in range(3):
    kk = float(np.sum(S[w] * Q[w])) - psi_rs  # sum_a Qr'_a - psi (saturated, Qr' = s Q)
    e2 = 0.0
    for b in (0, 1):
        e2 += S[w, b] ** 2 * Q[w, b] * (1 - Q[w, b]) / gcomp[w, b]
    var += P_W[w] * (e2 + kk**2)
sd_rs = np.sqrt(var)
print(f"RM stochastic s(1|W)=(0.2,0.8,0.8): psi={psi_rs:.6f} curve SD={sd_rs:.4f}")
for n in GRID:
    sh = C * n ** (-1 / 3)
    g1n = expit(logit(G1) + sh * (2 * d - 1))
    gn = np.column_stack([1 - g1n, g1n])
    bias = float(np.sum(P_W[:, None] * S * G * Q / gn)) - psi_rs
    disp = np.sqrt(n) * bias / sd_rs
    print(f"  n={n:5d} bias={bias:+.5f} displacement={disp:+.3f} P(detect)={detect(disp):.3f}")
