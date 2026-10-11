"""Review probe for X21 rev3.3 (not evidence). Light: quadrature, exact sums, small Monte Carlo.

Parts
  A  PD truths, curve SDs and separations, by Gauss-Legendre quadrature split at W1 = 0
     (independent of the planner's trapezoid grid).
  B  PD population remainder under the declared scaled-logit perturbation, and under a smooth
     level-set-breaking offset eps (1 + W2), at n from 2e3 to 2e7 (does sqrt(n) R / SD grow?).
  C  The first-order influence curve of the targeted IPTW when g is a fitted parametric GLM:
     IC_true = IC_Th1 - c' I^-1 X (A - g1), c = E[(Q_k - Qr*_k) dg_k/g_k] (adjusted for the
     tilt). Ratio of the reported (Theorem 1) curve SD to the true SD, for PD keys and law P.
  D  Monte Carlo check of C on PD at n = 2,000, in sample, correct GLM and rate_scaled GLM.
  E  Cross-fitted cluster gaps: fold-to-fold SD of the out-of-fold fitted logit, for the MA
     arm composites (law TWO) and the CN response and ey0 composite (law C l1), 10 folds.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

rng = np.random.default_rng(20261007)

# ---------------------------------------------------------------- quadrature on law PD
x, wq = np.polynomial.legendre.leggauss(1500)
half_w1 = np.concatenate([x - 1.0, x + 1.0])  # [-2, 0] and [0, 2]
half_wt = np.concatenate([wq, wq]) / 4.0       # U(-2, 2) density 1/4
W1 = np.concatenate([half_w1, half_w1])
W2 = np.concatenate([np.zeros_like(half_w1), np.ones_like(half_w1)])
MASS = np.concatenate([half_wt, half_wt]) * 0.5
assert abs(MASS.sum() - 1.0) < 1e-12


def law(kappa):
    lg1 = -W1 + 2.0 * W1 * W2
    g1 = expit(lg1)
    q0 = g1.copy()
    q1 = expit(lg1 + 0.2 + kappa * W1)
    return lg1, g1, q0, q1


D_RULE = (W1 > 0).astype(float)
S1 = expit(W1)


def basis(g, degree=3):
    lv = logit(g)
    return np.column_stack([lv**j for j in range(degree + 1)])


def logistic_limit(X, wt, m):
    beta = np.zeros(X.shape[1])
    for _ in range(200):
        p = expit(X @ beta)
        hess = (X * (wt * p * (1 - p))[:, None]).T @ X
        step = np.linalg.solve(hess, X.T @ (wt * (m - p)))
        beta += step
        if np.max(np.abs(step)) < 1e-14:
            break
    return expit(X @ beta)


def ols_limit(X, wt, m):
    return X @ np.linalg.solve((X * wt[:, None]).T @ X, X.T @ (wt * m))


def keys(kappa):
    """Each key: list of components (g_true, m = E(T | I = 1, W), v2 = E(T^2 | I = 1, W),
    dg sign for d g / d beta relative to g1 (1 - g1) X, fit)."""
    lg1, g1, q0, q1 = law(kappa)
    g0 = 1 - g1
    gd = np.where(D_RULE == 1, g1, g0)
    qd = np.where(D_RULE == 1, q1, q0)
    sd_sign = 2 * D_RULE - 1
    s0 = 1 - S1
    return {
        "never": [(g0, q0, q0, -np.ones_like(g1), "logit")],
        "always": [(g1, q1, q1, np.ones_like(g1), "logit")],
        "d": [(gd, qd, qd, sd_sign, "logit")],
        "s": [(g0, s0 * q0, s0**2 * q0, -np.ones_like(g1), "ols"),
              (g1, S1 * q1, S1**2 * q1, np.ones_like(g1), "ols")],
    }


def qr_limit(g, m, fit, degree=3):
    X = basis(g, degree)
    return logistic_limit(X, MASS * g, m) if fit == "logit" else ols_limit(X, MASS * g, m)


def curve_var(comps, K_per_comp, psi):
    """E[F^2] for F = sum_c [I_c T_c / g_c] - psi - sum_c K_c (I_c - g_c), where the
    components are the arms of one binary treatment (or a single indicator key)."""
    if len(comps) == 1:
        g, m, v2, _, _ = comps[0]
        K = K_per_comp[0]
        a = psi + K * (1 - g)
        e = g * (v2 / g**2 - 2 * (m / g) * a + a**2) + (1 - g) * (K * g - psi) ** 2
        return float(np.sum(MASS * e))
    (g0, m0, v0, _, _), (g1, m1, v1, _, _) = comps
    K = K_per_comp[1] - K_per_comp[0]  # coefficient on (A - g1)
    a1 = psi + K * (1 - g1)
    a0 = psi - K * g1
    e = g1 * (v1 / g1**2 - 2 * (m1 / g1) * a1 + a1**2) + g0 * (v0 / g0**2 - 2 * (m0 / g0) * a0 + a0**2)
    return float(np.sum(MASS * e))


print("== A. PD truths, curve SDs (cubic basis limit), separations")
ks = keys(1.0)
truth = {k: float(sum(np.sum(MASS * c[0] * (c[1] / c[0])) for c in v)) for k, v in ks.items()}
sds = {}
for k, comps in ks.items():
    Ks = [qr_limit(c[0], c[1], c[4]) / c[0] for c in comps]
    sds[k] = np.sqrt(curve_var(comps, Ks, truth[k]))
print("  truths " + ", ".join(f"{k}={v:.6f}" for k, v in truth.items()))
print("  curve SDs " + ", ".join(f"{k}={v:.4f}" for k, v in sds.items()))
for n in (2000, 3000):
    out = []
    for a, b in (("d", "never"), ("d", "always"), ("s", "never"), ("s", "always"), ("d", "s")):
        mcse = max(sds[a], sds[b]) / np.sqrt(n * 800)
        se1 = max(sds[a], sds[b]) / np.sqrt(n)
        out.append(f"{a}-{b} {abs(truth[a] - truth[b]) / mcse:.0f} MCSE ({abs(truth[a] - truth[b]) / se1:.2f} per-replicate SD)")
    print(f"  n={n}: " + "; ".join(out))


# ---------------------------------------------------------------- B. population remainder
def target_pop(g_true, m, g_start, fit, degree=3):
    g = g_start.copy()
    for _ in range(400):
        X = basis(g, degree)  # regression rows weighted by P(I = 1 | W) = g_true
        h = (logistic_limit(X, MASS * g_true, m) if fit == "logit" else ols_limit(X, MASS * g_true, m)) / g
        score = float(np.sum(MASS * h * (g_true - g)))
        if abs(score) < 1e-14:
            break
        lg = logit(g)
        eps = brentq(lambda e: float(np.sum(MASS * h * (g_true - expit(lg + e * h)))), -20, 20, xtol=1e-16)
        g = expit(lg + eps * h)
    return g


def perturbed_g1(kind, n, lg1):
    eps = 2.0 * n ** (-1.0 / 3.0)
    if kind == "scaled":
        return expit((1 + eps) * lg1)
    return expit(lg1 + eps * (1 + W2))  # smooth, breaks the level sets


print("== B. sqrt(n) x targeted population remainder / curve SD (cubic basis)")
lg1, g1, q0, q1 = law(1.0)
for kind in ("scaled", "undirected"):
    for n in (2_000, 3_000, 20_000, 200_000, 2_000_000, 20_000_000):
        g1n = perturbed_g1(kind, n, lg1)
        parts = []
        for k in ("never", "d", "s"):
            rem = 0.0
            for (g_true, m, v2, sign, fit) in ks[k]:
                g_start = np.where(sign > 0, g1n, 1 - g1n)
                gstar = target_pop(g_true, m, g_start, fit)
                rem += float(np.sum(MASS * g_true * m / gstar)) - float(np.sum(MASS * m))
            parts.append(f"{k} {np.sqrt(n) * rem / sds[k]:+.4f}")
        print(f"  {kind:10s} n={n:>10,d}: " + ", ".join(parts))


# ---------------------------------------------------------------- C. first-order curve with a GLM g
def true_vs_reported(kappa, degree=3):
    ks_ = keys(kappa)
    lg1_, g1_, _, _ = law(kappa)
    X = np.column_stack([np.ones_like(W1), W1, W2, W1 * W2])
    Ibb = (X * (MASS * g1_ * (1 - g1_))[:, None]).T @ X
    out = {}
    for k, comps in ks_.items():
        psi = float(sum(np.sum(MASS * c[1]) for c in comps))
        Ks_rep, Ks_true, ctot = [], [], np.zeros(4)
        for (g, m, v2, sign, fit) in comps:
            H = qr_limit(g, m, fit, degree) / g
            dg = (sign * g1_ * (1 - g1_))[:, None] * X  # d g_k / d beta
            a_e = float(np.sum(MASS * m * (1 - g) * H))
            I_ee = float(np.sum(MASS * H**2 * g * (1 - g)))
            alpha = a_e / I_ee
            a_b = (MASS * m / g) @ dg
            I_eb = (MASS * H) @ dg
            ctot += a_b - alpha * I_eb
            Ks_rep.append(H)
            Ks_true.append(alpha * H)
        b = X @ np.linalg.solve(Ibb, ctot)  # coefficient on (A - g1)
        # express b on each component's (I - g) scale: I_c - g_c = sign_c (A - g1)
        if len(comps) == 1:
            Ks_true[0] = Ks_true[0] + comps[0][3] * b
        else:
            Ks_true[1] = Ks_true[1] + b  # K = K1 - K0 multiplies (A - g1)
        v_rep = curve_var(comps, Ks_rep, psi)
        v_true = curve_var(comps, Ks_true, psi)
        out[k] = (np.sqrt(v_rep), np.sqrt(v_true), np.sqrt(v_rep / v_true))
    return out


print("== C. reported (Theorem 1) curve SD / true first-order SD, correct GLM for g")
for label, kappa in (("law P (kappa=0)", 0.0), ("law PD (kappa=1)", 1.0)):
    for degree in (3, 9):
        res = true_vs_reported(kappa, degree)
        print(f"  {label}, Qr basis degree {degree}: " + ", ".join(
            f"{k} {v[0]:.4f}/{v[1]:.4f}={v[2]:.3f}" for k, v in res.items()))


def key_curves(kappa, degree=3):
    """Each key's reported and true curve as a function of (A, Y) on the quadrature rows,
    returned as dict key -> (rep, true), each a dict (a, y) -> array."""
    ks_ = keys(kappa)
    _, g1_, q0_, q1_ = law(kappa)
    X = np.column_stack([np.ones_like(W1), W1, W2, W1 * W2])
    Ibb = (X * (MASS * g1_ * (1 - g1_))[:, None]).T @ X
    out = {}
    for k, comps in ks_.items():
        psi = float(sum(np.sum(MASS * c[1]) for c in comps))
        ctot = np.zeros(4)
        parts = []
        for (g, m, v2, sign, fit) in comps:
            H = qr_limit(g, m, fit, degree) / g
            dg = (sign * g1_ * (1 - g1_))[:, None] * X
            alpha = float(np.sum(MASS * m * (1 - g) * H)) / float(np.sum(MASS * H**2 * g * (1 - g)))
            ctot += (MASS * m / g) @ dg - alpha * ((MASS * H) @ dg)
            parts.append((g, m, sign, H, alpha))
        b = X @ np.linalg.solve(Ibb, ctot)
        curves = {}
        for kind in ("rep", "true"):
            vals = {}
            for a in (0, 1):
                for y in (0, 1):
                    f = -psi * np.ones_like(W1)
                    for (g, m, sign, H, alpha) in parts:
                        # the component's indicator at A = a: arm keys by sign; d key by the rule
                        if k == "d":
                            ind = (a == D_RULE).astype(float)
                        else:
                            ind = np.full_like(W1, float(a == (1 if sign[0] > 0 else 0)))
                        tgt = m / np.where(m == 0, 1, (q1_ if a == 1 else q0_)) * y if k == "s" else y
                        f = f + ind * tgt / g - (H if kind == "rep" else alpha * H) * (ind - g)
                    if kind == "true":
                        f = f - b * (a - g1_)
                    vals[(a, y)] = f
            curves[kind] = vals
        out[k] = curves
    return out


def joint_var(curves, coef):
    _, g1_, q0_, q1_ = law(1.0)
    pa = {1: g1_, 0: 1 - g1_}
    qa = {1: q1_, 0: q0_}
    res = {}
    for kind in ("rep", "true"):
        e = np.zeros_like(W1)
        for a in (0, 1):
            for y in (0, 1):
                f = sum(c * curves[k][kind][(a, y)] for k, c in coef.items())
                e = e + pa[a] * (qa[a] if y == 1 else 1 - qa[a]) * f**2
        res[kind] = float(np.sum(MASS * e))
    return np.sqrt(res["rep"] / res["true"])


cv = key_curves(1.0)
print("  PD contrasts, reported/true SD: "
      + ", ".join(f"{name} {joint_var(cv, coef):.3f}" for name, coef in (
          ("ey_regime[d]", {"d": 1}), ("ey_regime[s]", {"s": 1}),
          ("ate_regime[d] = d - never", {"d": 1, "never": -1}),
          ("ate_regime[s] = s - never", {"s": 1, "never": -1}))))


# ---------------------------------------------------------------- D. Monte Carlo on PD
def fit_glm(X, y):
    beta = np.zeros(X.shape[1])
    for _ in range(50):
        p = expit(X @ beta)
        step = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X, X.T @ (y - p))
        beta += step
        if np.max(np.abs(step)) < 1e-12:
            break
    return X @ beta


def iptw_key(I, T, g, fit):
    """Targeted IPTW for one indicator key, in sample, cubic basis. Returns psi, IC."""
    n = I.size
    for _ in range(100):
        B = basis(np.clip(g, 1e-6, 1 - 1e-6))
        rows = I == 1
        if fit == "logit":
            beta = np.zeros(4)
            for _ in range(50):
                p = expit(B[rows] @ beta)
                step = np.linalg.solve((B[rows] * (p * (1 - p))[:, None]).T @ B[rows], B[rows].T @ (T[rows] - p))
                beta += step
                if np.max(np.abs(step)) < 1e-12:
                    break
            qr = expit(B @ beta)
        else:
            qr = B @ np.linalg.lstsq(B[rows], T[rows], rcond=None)[0]
        h = qr / g
        score = np.mean(h * (I - g))
        if abs(score) < 1e-10:
            break
        lg = logit(g)
        eps = brentq(lambda e: float(np.mean(h * (I - expit(lg + e * h)))), -20, 20, xtol=1e-14)
        g = np.clip(expit(lg + eps * h), 0.01, 0.99)
    psi = float(np.mean(I * T / g))
    ic = I * T / g - psi - h * (I - g)
    return psi, ic


def draw_pd(n):
    w1 = rng.uniform(-2, 2, n)
    w2 = rng.integers(0, 2, n).astype(float)
    lg = -w1 + 2 * w1 * w2
    a = (rng.uniform(size=n) < expit(lg)).astype(float)
    y = (rng.uniform(size=n) < expit(lg + a * (0.2 + w1))).astype(float)
    return w1, w2, a, y


print("== D. Monte Carlo, PD, n = 2,000, in sample, R = 400 per learner")
n, R = 2000, 400
for learner in ("correct", "rate_scaled"):
    est = {"d": [], "s": []}
    se = {"d": [], "s": []}
    for _ in range(R):
        w1, w2, a, y = draw_pd(n)
        X = np.column_stack([np.ones(n), w1, w2, w1 * w2])
        lgn = fit_glm(X, a)
        if learner == "rate_scaled":
            lgn = (1 + 2 * n ** (-1 / 3)) * lgn
        g1n = expit(lgn)
        d = (w1 > 0).astype(float)
        B = (a == d).astype(float)
        gd = np.where(d == 1, g1n, 1 - g1n)
        psi, ic = iptw_key(B, y, gd, "logit")
        est["d"].append(psi)
        se["d"].append(np.std(ic) / np.sqrt(n))
        s1 = expit(w1)
        p1, ic1 = iptw_key(a, s1 * y, g1n, "ols")
        p0, ic0 = iptw_key(1 - a, (1 - s1) * y, 1 - g1n, "ols")
        est["s"].append(p0 + p1)
        se["s"].append(np.std(ic0 + ic1) / np.sqrt(n))
    for k in ("d", "s"):
        e = np.array(est[k])
        s = np.array(se[k])
        cover = np.mean(np.abs(e - truth[k]) <= 1.96 * s)
        print(f"  {learner:11s} {k}: bias/SD {(e.mean() - truth[k]) / e.std(ddof=1):+.3f}, "
              f"mean SE / empirical SD {s.mean() / e.std(ddof=1):.3f}, coverage {cover:.3f}")


# ---------------------------------------------------------------- E. cross-fitted cluster gaps
def fold_ids(n, k=10):
    return rng.permutation(np.arange(n) % k)


def cell_mean(mask_num, mask_den):
    den = mask_den.sum()
    return mask_num.sum() / den if den else np.nan


TWO_PW = np.array([1 / 2, 1 / 4, 1 / 4])
TWO_G = np.array([[5 / 8, 3 / 8], [2 / 8, 6 / 8], [4 / 8, 4 / 8]])
TWO_PA = np.array([[3 / 4, 3 / 4], [2 / 4, 3 / 4], [2 / 4, 2 / 4]])
TWO_PI = np.array([[2 / 4, 3 / 4], [3 / 4, 1 / 4], [1 / 4, 2 / 4]])


def ma_gaps(n, reps=200):
    true = logit(TWO_G * TWO_PA * TWO_PI)
    sds = []
    for _ in range(reps):
        w = rng.choice(3, n, p=TWO_PW)
        a = (rng.uniform(size=n) < TWO_G[w, 1]).astype(int)
        da = rng.uniform(size=n) < TWO_PA[w, a]
        dl = np.where(da, rng.uniform(size=n) < TWO_PI[w, a], rng.uniform(size=n) < 0.5)
        f = fold_ids(n)
        logits = np.empty((10, 3, 2))
        for k in range(10):
            tr = f != k
            for ww in range(3):
                rec = cell_mean(da & tr & (w == ww), tr & (w == ww))
                for aa in range(2):
                    cond = cell_mean(da & tr & (w == ww) & (a == aa), da & tr & (w == ww))
                    resp = cell_mean(dl & da & tr & (w == ww) & (a == aa), da & tr & (w == ww) & (a == aa))
                    logits[k, ww, aa] = logit(rec * cond * resp)
        sds.append(logits.std(axis=0, ddof=1))
    sd = np.mean(sds, axis=0)
    for aa in range(2):
        order = np.argsort(true[:, aa])
        gaps = np.diff(true[order, aa])
        j = int(np.argmin(gaps))
        pair = (order[j], order[j + 1])
        worst = max(sd[pair[0], aa], sd[pair[1], aa])
        print(f"  MA n={n} arm {aa}: smallest gap {gaps[j]:.3f} (W={pair[0]} vs W={pair[1]}), "
              f"fold-to-fold SD of those cells {sd[pair[0], aa]:.3f}/{sd[pair[1], aa]:.3f}, "
              f"gap / (5 x larger SD) = {gaps[j] / (5 * worst):.2f}")


C_PW = np.array([0.50, 0.30, 0.20])
C_G = np.array([0.40, 0.60, 0.25])
C_PI = np.array([[0.25, 0.30], [0.50, 0.60], [0.90, 0.80]])


def cn_gaps(n, reps=200):
    sd_pi, sd_c0 = [], []
    for _ in range(reps):
        w = rng.choice(3, n, p=C_PW)
        a = (rng.uniform(size=n) < C_G[w]).astype(int)
        dl = rng.uniform(size=n) < C_PI[w, a]
        f = fold_ids(n)
        lp = np.empty((10, 3, 2))
        lc = np.empty((10, 3))
        for k in range(10):
            tr = f != k
            for ww in range(3):
                g1h = cell_mean((a == 1) & tr & (w == ww), tr & (w == ww))
                for aa in range(2):
                    lp[k, ww, aa] = logit(cell_mean(dl & tr & (w == ww) & (a == aa), tr & (w == ww) & (a == aa)))
                lc[k, ww] = logit((1 - g1h) * expit(lp[k, ww, 0]))
        sd_pi.append(lp.std(axis=0, ddof=1))
        sd_c0.append(lc.std(axis=0, ddof=1))
    sp = np.mean(sd_pi, axis=0)
    sc = np.mean(sd_c0, axis=0)
    print(f"  CN n={n} pi: gap 0.251 (W=0, A=0 vs A=1), fold-to-fold SD {sp[0, 0]:.3f}/{sp[0, 1]:.3f}, "
          f"gap / (5 x larger SD) = {0.2513 / (5 * max(sp[0, 0], sp[0, 1])):.2f}")
    tc = logit((1 - C_G) * C_PI[:, 0])
    order = np.argsort(tc)
    gaps = np.diff(tc[order])
    j = int(np.argmin(gaps))
    pair = (order[j], order[j + 1])
    print(f"  CN n={n} ey0 composite: smallest gap {gaps[j]:.3f} (W={pair[0]} vs W={pair[1]}), "
          f"fold-to-fold SD {sc[pair[0]]:.3f}/{sc[pair[1]]:.3f}, "
          f"gap / (5 x larger SD) = {gaps[j] / (5 * max(sc[pair[0]], sc[pair[1]])):.2f}")


print("== E. cross-fitted cluster gaps (10 folds, saturated factor fits, 200 draws)")
for n in (2000, 3000):
    ma_gaps(n)
    cn_gaps(n)
