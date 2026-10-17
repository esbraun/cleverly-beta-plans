"""Deterministic W12 sketch: fixed two-cell design, saturated logistic, exact binomial enumeration."""
import numpy as np
from scipy.stats import binom
gs = np.array([0.3, 0.6])

def analytic_B(n, insample=True, K=5, drop=None):
    # design: half rows x=(1,0), half x=(1,1); population (expected) version of plan's B
    nx = n // 2
    X = np.array([[1.0, 0.0], [1.0, 1.0]])
    q = gs * (1 - gs)
    ntr = nx if insample else nx * (K - 1) // K   # train rows per cell
    nte = nx if insample else nx // K             # test rows per cell, per fold
    J = (X * (ntr * q)[:, None]).T @ X
    Ji = np.linalg.inv(J)
    lev = np.einsum("ij,jk,ik->i", X, Ji, X)
    # per-cell expected f' and f'' of alpha^2 (ATE): E[f1|x] = -2/g^2 + 2/(1-g)^2 ; E[f2|x] = 6/g^3+6/(1-g)^3
    Ef1 = -2 / gs**2 + 2 / (1 - gs) ** 2
    Ef2 = 6 / gs**3 + 6 / (1 - gs) ** 3
    grad = Ef1 * q
    hess = Ef2 * q**2 + Ef1 * q * (1 - 2 * gs)
    D = (X * (nte * grad)[:, None]).sum(0) / n
    G = (X * (nte * hess)[:, None]).T @ X / n
    a = ((ntr * q * (1 - 2 * gs)) * lev) @ X
    beta = -0.5 * Ji @ a
    # c (in-sample): n^-1 sum grad(alpha^2)^T J^-1 s ; E[(f1 q)(A-g) | x] : f1 = -2A/g^3 + 2(1-A)/(1-g)^3
    # E[f1 (A-g)] = -2(1-g)/g^2 * g ... compute: A=1: f1=-2/g^3, A-g=1-g ; A=0: f1=2/(1-g)^3, A-g=-g
    Ef1s = gs * (-2 / gs**3) * (1 - gs) + (1 - gs) * (2 / (1 - gs) ** 3) * (-gs)
    c = (nx * Ef1s * q * lev).sum() / n if insample else 0.0
    folds = 1 if insample else K
    terms = {"Dbeta": folds * D @ beta, "trGV": folds * 0.5 * np.trace(G @ Ji), "c": c}
    return sum(v for k, v in terms.items() if k != drop), terms

def exact_bias(n, insample=True, K=5):
    nx = n // 2
    nu = np.sum(0.5 * (1 / gs + 1 / (1 - gs)))
    tot = 0.0
    for g in gs:
        m = nx if insample else nx * (K - 1) // K
        k = np.arange(1, m)
        p = binom.pmf(k, m, g)
        gh = k / m
        if insample:
            val = 1 / gh + 1 / (1 - gh)
        else:
            val = g / gh**2 + (1 - g) / (1 - gh) ** 2
        tot += 0.5 * (p @ val) / p.sum()
    return tot - nu

for ins in (True, False):
    for n in (200, 400, 800, 1600, 3200):
        B, t = analytic_B(n, ins)
        e = exact_bias(n, ins)
        print("insample" if ins else "crossfit", n, f"n*exact {n*e:.4f}  n*B {n*B:.4f}  n*B(no beta) {n*analytic_B(n,ins,drop='Dbeta')[0]:.4f}  terms", {k: round(n*v, 4) for k, v in t.items()})
