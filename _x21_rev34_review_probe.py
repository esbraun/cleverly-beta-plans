"""Rev3.4 review probe (not evidence). Small and single-process.

A. VL1 and VL0 population fixed point under the `lsb` learner at n = 1,000, 2,000, 4,000:
   g_n = expit(logit g_0 + n^(-1/3) W2) (the GLM's own sampling error is O(n^-1/2) and adds
   variance, not first-order bias), Qr = population logistic GLM of Y on (1, l, l^2, l^3),
   l = logit g, among A = 1, refitted after each tilt, as the verifier's estimator does.
   Reports sqrt(n) * (psi(g*) - psi_0) / SD for SD = the true first-order SD under the GLM
   (VL1: Theorem 1 SD with the projection; VL0: the Theorem 1 SD, which is exact under H1),
   and the first-order term alone.
B. Analytic pass probabilities: SE-ratio band at R_CAL for a true ratio of 1.00, 0.99, 0.98;
   bias_equivalent at R_BIAS = 400 for b = 0, 0.05, 0.065; the 99% ratio interval of the
   reporting spread cell excluding 1 at R = 400, 800, 1,200 for true ratios 1.09 and 1.1145.
C. Law MA (TWO) cross-fitted, arm 1: within-draw across-fold SD of the out-of-fold composite
   logit at n = 6,000 (200 draws), the rev3.3 Part E code, and gap / (5 x larger SD).
"""

import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm, t

# ---------------------------------------------------------------- A
x, wq = np.polynomial.hermite_e.hermegauss(80)
wq = wq / wq.sum()
W1, W2 = np.meshgrid(x, x, indexing="ij")
W1 = W1.ravel()
W2 = W2.ravel()
PW = np.outer(wq, wq).ravel()
# Drop the far-tail nodes (mass below 1e-13 each, about 1e-11 in total): there the cubic
# basis in logit g overflows the population IRLS, and they cannot move a fourth decimal.
_keep = PW > 1e-13
W1, W2, PW = W1[_keep], W2[_keep], PW[_keep] / PW[_keep].sum()
LG0 = 0.6 * W1 + 0.3 * W2
G0 = expit(LG0)
LAWS = {
    "VL1": expit(-0.2 - 1.0 * W1 + 2.0 * W2),
    "VL0": expit(0.1 + 1.5 * LG0),
}


def qr_fit(g, q):
    """Population logistic GLM of Y on (1, l, l^2, l^3), l = logit g, among A = 1."""
    lg = logit(g)
    X = np.column_stack([np.ones_like(lg), lg, lg**2, lg**3])
    w = PW * G0
    beta = np.zeros(4)
    for _ in range(100):
        mu = expit(X @ beta)
        grad = X.T @ (w * (q - mu))
        hess = (X * (w * mu * (1 - mu))[:, None]).T @ X
        step = np.linalg.solve(hess, grad)
        beta += step
        if np.max(np.abs(step)) < 1e-13:
            break
    return expit(X @ beta)


def fixed_point(g, q):
    for _ in range(200):
        qr = qr_fit(g, q)
        h = qr / g
        score = np.sum(PW * h * (G0 - g))
        if abs(score) < 1e-14:
            break
        eps = 0.0
        for _ in range(100):
            gs = expit(logit(g) + eps * h)
            f = np.sum(PW * h * (G0 - gs))
            df = -np.sum(PW * h * h * gs * (1 - gs))
            eps -= f / df
            if abs(f) < 1e-15:
                break
        g = expit(logit(g) + eps * h)
    return g, qr


def sds(q):
    """Theorem 1 SD and the true SD under the correct GLM on (1, W1, W2)."""
    psi = np.sum(PW * q)
    # Qr_0 = E(Q | g_0): g_0 is a function of LG0 only. Exact: condition on LG0 by rotating.
    # LG0 = 0.6 W1 + 0.3 W2; orthogonal direction U = (0.3 W1 - 0.6 W2)/s.
    s = np.hypot(0.6, 0.3)
    z_lg = LG0 / s
    # inner expectation over U given z_lg, by a separate 1-D quadrature
    xu, wu = np.polynomial.hermite_e.hermegauss(80)
    wu = wu / wu.sum()
    a1, a2 = 0.6 / s, 0.3 / s
    b1, b2 = 0.3 / s, -0.6 / s
    w1 = a1 * z_lg[:, None] + b1 * xu[None, :]
    w2 = a2 * z_lg[:, None] + b2 * xu[None, :]
    if q is LAWS["VL1"]:
        qq = expit(-0.2 - 1.0 * w1 + 2.0 * w2)
    else:
        qq = expit(0.1 + 1.5 * (0.6 * w1 + 0.3 * w2))
    qr0 = qq @ wu
    g = G0
    var_th1 = np.sum(PW * ((q * (1 - q) + (q - qr0) ** 2) / g + 2 * (q - qr0) * (qr0 - psi) + (qr0 - psi) ** 2))
    X = np.column_stack([np.ones_like(W1), W1, W2])
    info = (X * (PW * g * (1 - g))[:, None]).T @ X
    c = X.T @ (PW * (q - qr0) * (1 - g))
    var_true = var_th1 - c @ np.linalg.solve(info, c)
    return psi, np.sqrt(var_th1), np.sqrt(var_true), qr0


print("== A. VL laws, lsb learner, population fixed point")
for name, q in LAWS.items():
    psi0, sd_th1, sd_true, qr0 = sds(q)
    print(f"  {name}: psi_0 {psi0:.6f}, Theorem 1 SD {sd_th1:.4f}, true SD under GLM {sd_true:.4f}, "
          f"ratio {sd_th1 / sd_true:.4f}, L2(Q - Qr) {np.sqrt(np.sum(PW * G0 * (q - qr0) ** 2) / np.sum(PW * G0)):.3f}")
    for n in (1000, 2000, 4000):
        d = n ** (-1 / 3)
        g_n = expit(LG0 + d * W2)
        gs, _ = fixed_point(g_n, q)
        psi = np.sum(PW * G0 * q / gs)
        first = -np.sum(PW * (q - qr0) * (g_n - G0) / G0)
        scale = np.sqrt(n) / sd_true
        print(f"    n={n}: bias/SD {(psi - psi0) * scale:+.3f} (first-order term {first * scale:+.3f})")

# ---------------------------------------------------------------- B
print("== B. analytic pass probabilities")
for R in (1800, 2000, 2200):
    s = np.sqrt(1 / (2 * R) + 0.03**2 / R)
    hw = 2.576 * s
    lo, hi = 0.93 + hw, 1.07 - hw
    out = []
    for r in (1.00, 0.99, 0.98):
        out.append(f"r={r:.2f}: {norm.cdf((hi - r) / s) - norm.cdf((lo - r) / s):.2f}")
    print(f"  SE band, R_CAL={R}: " + ", ".join(out))
R = 400
hw = t.ppf(0.995, R - 1) / np.sqrt(R)
lim = 0.25 - hw
se = 1 / np.sqrt(R)
for b in (0.0, 0.05, 0.065):
    print(f"  bias_equivalent, R={R}, b={b}: P(pass) {norm.cdf((lim - b) / se) - norm.cdf((-lim - b) / se):.3f}")
for b in (-0.70, -0.74):
    print(f"  control, R={R}, b={b}: P(interval outside margin) {norm.cdf((-(0.25 + hw) - b) / se):.4f}")
for R in (400, 800, 1200):
    s = np.sqrt(1 / (2 * R))
    for r in (1.09, 1.1145):
        print(f"  spread cell, R={R}, true ratio {r}: P(99% interval excludes 1) {norm.cdf((r - 1 - 2.576 * s) / s):.2f}")

# ---------------------------------------------------------------- C
print("== C. MA cross-fitted arm 1 at n = 6,000 (rev3.3 Part E code)")
rng = np.random.default_rng(34)
TWO_PW = np.array([1 / 2, 1 / 4, 1 / 4])
TWO_G = np.array([[5 / 8, 3 / 8], [2 / 8, 6 / 8], [4 / 8, 4 / 8]])
TWO_PA = np.array([[3 / 4, 3 / 4], [2 / 4, 3 / 4], [2 / 4, 2 / 4]])
TWO_PI = np.array([[2 / 4, 3 / 4], [3 / 4, 1 / 4], [1 / 4, 2 / 4]])


def cell_mean(num, den):
    d = den.sum()
    return num.sum() / d if d else np.nan


for n in (6000, 6500):
    true = logit(TWO_G * TWO_PA * TWO_PI)
    sdl = []
    for _ in range(200):
        w = rng.choice(3, n, p=TWO_PW)
        a = (rng.uniform(size=n) < TWO_G[w, 1]).astype(int)
        da = rng.uniform(size=n) < TWO_PA[w, a]
        dl = np.where(da, rng.uniform(size=n) < TWO_PI[w, a], rng.uniform(size=n) < 0.5)
        f = rng.permutation(np.arange(n) % 10)
        lg = np.empty((10, 3, 2))
        for k in range(10):
            tr = f != k
            for ww in range(3):
                rec = cell_mean(da & tr & (w == ww), tr & (w == ww))
                for aa in range(2):
                    cond = cell_mean(da & tr & (w == ww) & (a == aa), da & tr & (w == ww))
                    resp = cell_mean(dl & da & tr & (w == ww) & (a == aa), da & tr & (w == ww) & (a == aa))
                    lg[k, ww, aa] = logit(rec * cond * resp)
        sdl.append(lg.std(axis=0, ddof=1))
    sd = np.mean(sdl, axis=0)
    gap = abs(true[2, 1] - true[1, 1])
    worst = max(sd[1, 1], sd[2, 1])
    print(f"  n={n}: arm 1 gap {gap:.3f}, SDs {sd[1, 1]:.4f}/{sd[2, 1]:.4f}, gap/(5 x larger SD) {gap / (5 * worst):.2f}")
