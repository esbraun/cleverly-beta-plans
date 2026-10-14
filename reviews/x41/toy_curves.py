"""Toy check of the X41 plan's stacked ICE (2.3) and IPW (2.4) curves.

T = 2, continuous W and L2, binary A1, A2, censoring C1, C2, binary Y. Static plan (1, 1).
Main-terms logistic GLMs fitted by Newton. Influence curves are compared with a central
finite difference of the full estimator in each unit's observation weight (plan W6), and
the stacked SE is compared with a Monte Carlo SD.
"""

from __future__ import annotations

import sys

import numpy as np


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def glm_logit(X, y, w, tol=1e-14, max_iter=100):
    beta = np.zeros(X.shape[1])
    for _ in range(max_iter):
        m = expit(X @ beta)
        grad = X.T @ (w * (y - m))
        hess = (X * (w * m * (1 - m))[:, None]).T @ X
        step = np.linalg.solve(hess, grad)
        beta = beta + step
        if np.max(np.abs(step)) < tol:
            break
    return beta


def draw(n, rng):
    W = rng.normal(size=n)
    A1 = rng.binomial(1, expit(0.3 + 0.5 * W))
    C1 = rng.binomial(1, expit(1.8 + 0.4 * W - 0.5 * A1))
    L2 = 0.5 * W + 0.4 * A1 + rng.normal(size=n)
    A2 = rng.binomial(1, expit(-0.2 + 0.6 * L2 + 0.5 * A1))
    C2 = rng.binomial(1, expit(1.6 + 0.4 * L2 + 0.4 * A2))
    Y = rng.binomial(1, expit(-0.5 + 0.4 * W + 0.6 * L2 + 0.4 * A1 + 0.5 * A2))
    # censoring masks later nodes
    L2 = np.where(C1 == 1, L2, 0.0)
    A2 = np.where(C1 == 1, A2, 0)
    C2 = np.where(C1 == 1, C2, 0)
    Y = np.where(C2 == 1, Y, 0)
    return dict(W=W, A1=A1, C1=C1, L2=L2, A2=A2, C2=C2, Y=Y)


def designs(d):
    n = d["W"].size
    one = np.ones(n)
    return dict(
        g1=np.column_stack([one, d["W"]]),
        c1=np.column_stack([one, d["W"], d["A1"]]),
        g2=np.column_stack([one, d["W"], d["A1"], d["L2"]]),
        c2=np.column_stack([one, d["W"], d["A1"], d["L2"], d["A2"]]),
        q1=np.column_stack([one, d["W"]]),
        q2=np.column_stack([one, d["W"], d["L2"]]),
    )


def ice(d, w, full=False):
    X = designs(d)
    R1 = (d["A1"] == 1) & (d["C1"] == 1)
    R2 = R1 & (d["A2"] == 1) & (d["C2"] == 1)
    b2 = glm_logit(X["q2"][R2], d["Y"][R2].astype(float), w[R2])
    m2 = expit(X["q2"] @ b2)
    b1 = glm_logit(X["q1"][R1], m2[R1], w[R1])
    m1 = expit(X["q1"] @ b1)
    psi = np.sum(w * m1) / np.sum(w)
    if not full:
        return psi
    n = w.size
    wn = w / w.mean()
    M2 = (X["q2"] * (wn * R2 * m2 * (1 - m2))[:, None]).T @ X["q2"] / n
    M1 = (X["q1"] * (wn * R1 * m1 * (1 - m1))[:, None]).T @ X["q1"] / n
    a1 = (X["q1"] * (wn * m1 * (1 - m1))[:, None]).sum(0) / n
    # correct chain: N1 = P_n[w R1 phi1 (m2' phi2)^T], p1 x p2
    N1 = (X["q1"] * (wn * R1)[:, None]).T @ (X["q2"] * (m2 * (1 - m2))[:, None]) / n
    a2 = np.linalg.solve(M1.T, a1) @ N1
    U1 = X["q1"] * (wn * R1 * (m2 - m1))[:, None]
    U2 = X["q2"] * (wn * R2 * (d["Y"] - m2))[:, None]
    t1 = U1 @ np.linalg.solve(M1, a1)
    t2 = U2 @ np.linalg.solve(M2, a2)
    first = wn * (m1 - psi)
    return psi, first + t1 + t2, first


def mechanisms(d, w):
    X = designs(d)
    at2 = d["C1"] == 1
    fits = {}
    rows = {"g1": np.ones_like(at2), "c1": np.ones_like(at2), "g2": at2, "c2": at2}
    target = {"g1": d["A1"], "c1": d["C1"], "g2": d["A2"], "c2": d["C2"]}
    for k in ("g1", "c1", "g2", "c2"):
        fits[k] = glm_logit(X[k][rows[k]], target[k][rows[k]].astype(float), w[rows[k]])
    return X, rows, target, fits


def ipw(d, w, full=False, sign=+1):
    X, rows, target, fits = mechanisms(d, w)
    # evaluate each factor at the plan's arm (1) on followers; censoring factor at retention
    p = {k: expit(X[k] @ fits[k]) for k in fits}
    lam = 1.0 / (p["g1"] * p["c1"] * p["g2"] * p["c2"])
    R = (d["A1"] == 1) & (d["C1"] == 1) & (d["A2"] == 1) & (d["C2"] == 1)
    f_num = np.where(R, lam * d["Y"], 0.0)
    f_den = np.where(R, lam, 0.0)
    ht = np.sum(w * f_num) / np.sum(w)
    hajek = np.sum(w * f_num) / np.sum(w * f_den)
    if not full:
        return ht, hajek
    n = w.size
    wn = w / w.mean()
    # scores and informations, block diagonal
    IFg = []
    dlog = []
    for k in ("g1", "c1", "g2", "c2"):
        Xk, rk, yk = X[k], rows[k], target[k].astype(float)
        mk = p[k]
        S = Xk * (wn * rk * (yk - mk))[:, None]
        I = (Xk * (wn * rk * mk * (1 - mk))[:, None]).T @ Xk / n
        IFg.append(S @ np.linalg.inv(I).T)  # n x p_k, IF of gamma_k
        # d log(factor at observed arm 1)/d gamma = (1 - m) x on followers
        dlog.append(Xk * (1 - mk)[:, None])
    IFg = np.hstack(IFg)
    dlog = np.hstack(dlog)
    # b = P_n[w R Y d lambda / d gamma], d lambda/d gamma = -lambda dlog
    b_num = -(dlog * (wn * f_num)[:, None]).sum(0) / n
    b_den = -(dlog * (wn * f_den)[:, None]).sum(0) / n
    fixed_ht = wn * f_num - ht
    if_ht = fixed_ht + sign * IFg @ b_num
    Pden = np.mean(wn * f_den)
    fixed_hj = (wn * f_num - hajek * wn * f_den) / Pden
    if_hj = (wn * f_num - hajek * wn * f_den + sign * IFg @ (b_num - hajek * b_den)) / Pden
    return ht, hajek, if_ht, if_hj, fixed_ht, fixed_hj


def fd_check(seed=1, n=200, h=1e-5):
    rng = np.random.default_rng(seed)
    d = draw(n, rng)
    w = np.ones(n)
    psi, IF, _ = ice(d, w, full=True)
    ht, hj, if_ht_plus, if_hj_plus, _, _ = ipw(d, w, full=True, sign=+1)
    _, _, if_ht_minus, if_hj_minus, _, _ = ipw(d, w, full=True, sign=-1)
    fd_ice = np.empty(n)
    fd_ht = np.empty(n)
    fd_hj = np.empty(n)
    for i in range(n):
        up = w.copy()
        up[i] += h
        dn = w.copy()
        dn[i] -= h
        fd_ice[i] = (ice(d, up) - ice(d, dn)) / (2 * h)
        a, b = ipw(d, up)
        c, e = ipw(d, dn)
        fd_ht[i] = (a - c) / (2 * h)
        fd_hj[i] = (b - e) / (2 * h)

    def rel(x, y):
        return np.max(np.abs(x - y)) / np.max(np.abs(y))

    print(f"n={n} psi_ice={psi:.6f} ht={ht:.6f} hajek={hj:.6f}")
    print(f"P_n IF ice={IF.mean():.2e} ht+={if_ht_plus.mean():.2e} hajek+={if_hj_plus.mean():.2e}")
    print(f"ICE stacked IF vs n*FD: max rel err {rel(IF, n * fd_ice):.2e}")
    print(f"HT  IF sign + (f - psi + b'I^-1 S): max rel err {rel(if_ht_plus, n * fd_ht):.2e}")
    print(f"HT  IF sign - (plan as written)  : max rel err {rel(if_ht_minus, n * fd_ht):.2e}")
    print(f"Hajek IF sign +: max rel err {rel(if_hj_plus, n * fd_hj):.2e}")
    print(f"Hajek IF sign -: max rel err {rel(if_hj_minus, n * fd_hj):.2e}")


def mc(reps=2000, n=500, seed=7):
    rng = np.random.default_rng(seed)
    est = np.empty((reps, 3))
    se = np.empty((reps, 6))
    for r in range(reps):
        d = draw(n, rng)
        w = np.ones(n)
        psi, IF, first = ice(d, w, full=True)
        ht, hj, if_ht, if_hj, fx_ht, fx_hj = ipw(d, w, full=True, sign=+1)
        est[r] = (psi, ht, hj)
        sd = lambda x: np.sqrt(np.mean(x**2) / n)  # noqa: E731
        se[r] = (sd(IF), sd(if_ht), sd(if_hj), sd(first), sd(fx_ht), sd(fx_hj))
    emp = est.std(axis=0, ddof=1)
    print(f"MC reps={reps} n={n}")
    for k, name in enumerate(("ICE", "HT", "Hajek")):
        print(f"  {name}: mean est {est[:, k].mean():.5f}  emp SD {emp[k]:.5f}  "
              f"stacked SE ratio {se[:, k].mean() / emp[k]:.3f}  "
              f"reduced-curve SE ratio {se[:, 3 + k].mean() / emp[k]:.3f}")


if __name__ == "__main__":
    fd_check()
    if len(sys.argv) > 1:
        mc(reps=int(sys.argv[1]))
