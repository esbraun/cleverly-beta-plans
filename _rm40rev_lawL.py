"""Independent check of law L: truths, non-H1 norm, predicted conservative SE ratio.

Reviewer probe for RM40 plan review. One process, numpy only, ~1e6 draws.
"""
import numpy as np

rng = np.random.default_rng(20261008)
N = 1_000_000
expit = lambda x: 1.0 / (1.0 + np.exp(-x))

W1 = rng.standard_normal(N)
W2 = rng.standard_normal(N)
s = 0.6 * W1 + 0.3 * W2
g0 = expit(s)
Q0 = lambda a, w1, w2: expit(-0.2 + 0.5 * a - w1 + 2 * w2)

# truths by 1-D Gauss-Hermite on the outcome index v = -W1 + 2W2 ~ N(0, 5)
x, w = np.polynomial.hermite_e.hermegauss(120)
w = w / w.sum()
psi = {a: float((w * expit(-0.2 + 0.5 * a + np.sqrt(5.0) * x)).sum()) for a in (0, 1)}
print("truths ey0=%.10f ey1=%.10f ate=%.10f" % (psi[0], psi[1], psi[1] - psi[0]))

# Q GLM limit on (1, A, W1): exact over A (weights g0, 1-g0) and over Y (mean Q0)
def glm_limit(Xa1, Xa0, y1, y0, wt1, wt0, iters=30):
    b = np.zeros(Xa1.shape[1])
    for _ in range(iters):
        p1, p0 = expit(Xa1 @ b), expit(Xa0 @ b)
        grad = Xa1.T @ (wt1 * (y1 - p1)) + Xa0.T @ (wt0 * (y0 - p0))
        H = (Xa1 * (wt1 * p1 * (1 - p1))[:, None]).T @ Xa1 + (Xa0 * (wt0 * p0 * (1 - p0))[:, None]).T @ Xa0
        b = b + np.linalg.solve(H, grad)
    return b

one = np.ones(N)
X1 = np.column_stack([one, one, W1])
X0 = np.column_stack([one, 0 * one, W1])
bQ = glm_limit(X1, X0, Q0(1, W1, W2), Q0(0, W1, W2), g0 / N, (1 - g0) / N)
print("Q GLM (1,A,W1) limit:", np.round(bQ, 5))
Qb1, Qb0 = expit(X1 @ bQ), expit(X0 @ bQ)

# E[f | s] by Gauss-Hermite along the perpendicular direction (W Gaussian)
v = np.array([0.6, 0.3]); vv = v @ v
e = np.array([-0.3, 0.6]) / np.sqrt(vv)
u, wu = np.polynomial.hermite_e.hermegauss(60); wu = wu / wu.sum()
def cond_s(fun):
    out = np.zeros(N)
    for uk, wk in zip(u, wu):
        a1 = s / vv * v[0] + uk * e[0]
        a2 = s / vv * v[1] + uk * e[1]
        out += wk * fun(a1, a2)
    return out
Qb1f = lambda a1, a2: expit(bQ[0] + bQ[1] + bQ[2] * a1)
Qb0f = lambda a1, a2: expit(bQ[0] + bQ[2] * a1)
Qr1 = cond_s(lambda a1, a2: Q0(1, a1, a2) - Qb1f(a1, a2))
Qr0 = cond_s(lambda a1, a2: Q0(0, a1, a2) - Qb0f(a1, a2))
F1 = Q0(1, W1, W2) - Qb1 - Qr1
F0 = Q0(0, W1, W2) - Qb0 - Qr0
print("L2(F) arm1=%.4f arm0=%.4f" % (np.sqrt((F1**2).mean()), np.sqrt((F0**2).mean())))

# influence curves with simulated A, Y
A = (rng.random(N) < g0).astype(float)
Y = (rng.random(N) < Q0(A, W1, W2)).astype(float)
D1 = A / g0 * (Y - Qb1) + Qb1 - psi[1] - Qr1 / g0 * (A - g0)
D0 = (1 - A) / (1 - g0) * (Y - Qb0) + Qb0 - psi[0] + Qr0 / (1 - g0) * (A - g0)
Xg = np.column_stack([one, W1, W2])
S = Xg * (A - g0)[:, None]
I = (Xg * (g0 * (1 - g0))[:, None]).T @ Xg / N
for name, D in (("ey1", D1), ("ey0", D0), ("ate", D1 - D0)):
    b = S.T @ D / N
    var = D.var(); proj = b @ np.linalg.solve(I, b)
    print("%s: sd(D#)=%.4f sd(projected)=%.4f predicted SE ratio=%.4f" % (name, np.sqrt(var), np.sqrt(var - proj), np.sqrt(var / (var - proj))))

# slow g control: predicted sqrt(n) R3 / SD at n = 1k, 4k, 16k (offset n^-1/3 W2)
for n in (1000, 4000, 16000):
    gn = expit(s + n ** (-1 / 3) * W2)
    R3 = (F1 * (g0 - gn) / g0).mean() - (F0 * ((1 - g0) - (1 - gn)) / (1 - g0)).mean()
    Dp = D1 - D0
    b = S.T @ Dp / N
    sdp = np.sqrt(Dp.var() - b @ np.linalg.solve(I, b))
    print("slow g n=%d: sqrt(n) R3 / SD(projected) = %.3f ; / SD(D#) = %.3f" % (n, np.sqrt(n) * R3 / sdp, np.sqrt(n) * R3 / Dp.std()))

# cubic reduction limit: least squares of (Q0 - Qbar) on (1, g, g^2, g^3) among A=1 (weight g0), arm 0 among A=0 on 1-g
P1 = np.column_stack([one, g0, g0**2, g0**3]); P0 = np.column_stack([one, 1 - g0, (1 - g0)**2, (1 - g0)**3])
c1 = np.linalg.lstsq(P1 * np.sqrt(g0)[:, None], (Q0(1, W1, W2) - Qb1) * np.sqrt(g0), rcond=None)[0]
c0 = np.linalg.lstsq(P0 * np.sqrt(1 - g0)[:, None], (Q0(0, W1, W2) - Qb0) * np.sqrt(1 - g0), rcond=None)[0]
Qc1, Qc0 = P1 @ c1, P0 @ c0
print("L2(Qr_true - Qr_cubic) arm1=%.4f arm0=%.4f" % (np.sqrt(((Qr1 - Qc1)**2).mean()), np.sqrt(((Qr0 - Qc0)**2).mean())))
Dc = (A / g0 * (Y - Qb1) + Qb1 - Qc1 / g0 * (A - g0)) - ((1 - A) / (1 - g0) * (Y - Qb0) + Qb0 + Qc0 / (1 - g0) * (A - g0))
Dc = Dc - Dc.mean()
b = S.T @ Dc / N
sdc = np.sqrt(Dc.var() - b @ np.linalg.solve(I, b))
print("cubic-reduction ATE: sd(D)=%.4f sd(projected)=%.4f ratio=%.4f" % (Dc.std(), sdc, Dc.std() / sdc))
for n in (1000, 4000, 16000):
    gn = expit(s + n ** (-1 / 3) * W2)
    G1 = Q0(1, W1, W2) - Qb1 - Qc1; G0 = Q0(0, W1, W2) - Qb0 - Qc0
    Rc = (G1 * (g0 - gn) / g0).mean() - (G0 * (gn - g0) / (1 - g0)).mean()
    print("slow g n=%d with cubic reduction: sqrt(n) R / SD(projected) = %.3f" % (n, np.sqrt(n) * Rc / sdc))
