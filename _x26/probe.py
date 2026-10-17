"""Probe: the plan-9 analytic B against a Monte Carlo of the plug-in nu^2 bias.

Binary law of make_linear_ate's mechanism: W ~ N(0, I_4), g = expit(0.3 W1 - 0.2 W2 + 0.1 W3).
Own Newton logistic fit (intercept + W1..W4), no truncation (inactive on this law).
ATE: alpha^2 = A/g^2 + (1-A)/(1-g)^2.   ATT (treated arm A=1 conditioning):
alpha^2 = h/p^2, h = A + (1-A) g^2/(1-g)^2, p = mean(A).
"""
import sys
import numpy as np

rng_master = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
R = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
K = 5
INTER = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
beta_true = np.array([INTER, 0.3, -0.2, 0.1, 0.0])
odds = np.exp(0.14 / 2)
_z = np.random.default_rng(99).standard_normal(4_000_000) * np.sqrt(0.14) + INTER
_g = 1 / (1 + np.exp(-_z))
NU_ATE = float(np.mean(1 / _g + 1 / (1 - _g)))
P_TRUE = float(np.mean(_g))
NU_ATT = float((P_TRUE + np.mean(_g**2 / (1 - _g))) / P_TRUE**2)
print('truths', NU_ATE, NU_ATT, P_TRUE)



def expit(z):
    return 1 / (1 + np.exp(-z))


def fit(x, a):
    th = np.zeros(x.shape[1])
    for _ in range(50):
        g = expit(x @ th)
        J = (x * (g * (1 - g))[:, None]).T @ x
        step = np.linalg.solve(J, x.T @ (a - g))
        th += step
        if np.max(np.abs(step)) < 1e-12:
            break
    return th


def pieces(x, a, th, train, test, n, kind, p):
    """Return T, D, G (test means / n) and J, M, a-vector, c-ingredients on train."""
    g = expit(x @ th)
    q = g * (1 - g)
    if kind == "ate":
        f = a / g**2 + (1 - a) / (1 - g) ** 2
        f1 = -2 * a / g**3 + 2 * (1 - a) / (1 - g) ** 3
        f2 = 6 * a / g**4 + 6 * (1 - a) / (1 - g) ** 4
        scale = 1.0
    else:
        f = a + (1 - a) * g**2 / (1 - g) ** 2
        f1 = (1 - a) * 2 * g / (1 - g) ** 3
        f2 = (1 - a) * (2 + 4 * g) / (1 - g) ** 4
        scale = 1 / p**2
    grad_coef = f1 * q * scale  # d alpha^2 / d theta = grad_coef * x
    hess_coef = (f2 * q**2 + f1 * q * (1 - 2 * q / q * 0 + 0) * 0) * scale  # placeholder
    hess_coef = (f2 * q**2 + f1 * q * (1 - 2 * g)) * scale
    xt = x[test]
    T = (f[test] * scale).sum() / n
    D = (grad_coef[test][:, None] * xt).sum(0) / n
    G = (xt * hess_coef[test][:, None]).T @ xt / n
    xr = x[train]
    J = (xr * q[train][:, None]).T @ xr
    Ji = np.linalg.inv(J)
    s = xr * (a[train] - g[train])[:, None]
    M = s.T @ s
    V_sand = Ji @ M @ Ji
    hlev = np.einsum("ij,jk,ik->i", xr, Ji, xr)
    avec = ((q * (1 - 2 * g))[train] * hlev) @ xr  # a_t = tr(J^-1 dJ/dtheta_t)
    beta_firth = -0.5 * Ji @ avec
    # general RSU: beta = Q{ sum grad s_i Q s_i + 1/2 h[Q S Q] } with sums; h_t = -dJ/dtheta_t
    # 1/2 Q h[V]:  h[V]_t = -sum_i q(1-2g) x_t x^T V x
    hv = -((q * (1 - 2 * g))[train] * np.einsum("ij,jk,ik->i", xr, V_sand, xr)) @ xr
    # first term: sum_i (-q_i x x^T) Ji s_i
    first = -(xr * (q[train] * np.einsum("ij,j->i", xr, 0 * th))[:, None]).sum(0)  # zero
    first = -((q[train] * (a[train] - g[train]) * hlev)[:, None] * xr).sum(0)
    beta_rsu = Ji @ (first + 0.5 * hv)
    # c, in-sample only: n^-1 sum grad(alpha_i^2)^T Ji s_i  (rows in both)
    c = ((grad_coef * q * 0 + grad_coef)[train] * (a[train] - g[train]) * hlev).sum() / n
    share = 0.0
    if kind == "att":
        # per-fold contributions are summed by caller; compute fold share of 3nu(1-p)/p etc. only once (caller)
        Dn = (f1 * q)[test].sum() / n  # E-part of d N/d theta_intercept restricted to test rows (unscaled)
        share = Dn
    return T, D, G, Ji, V_sand, beta_firth, beta_rsu, c, share


def one(rng, n):
    w = rng.standard_normal((n, 4))
    x = np.column_stack([np.ones(n), w])
    a = (rng.random(n) < expit(x @ beta_true)).astype(float)
    p = a.mean()
    out = {}
    idx = rng.permutation(n)
    folds = np.array_split(idx, K)
    for kind in ("ate", "att"):
        # in-sample
        th = fit(x, a)
        allr = np.arange(n)
        T, D, G, Ji, Vs, bf, br, c, Dn = pieces(x, a, th, allr, allr, n, kind, p)
        out[(kind, "in", "est")] = T
        if kind == "ate":
            g_ = expit(x @ th); al2 = a / g_**2 + (1 - a) / (1 - g_) ** 2
            psi = al2 - T + n * (x * (a - g_)[:, None]) @ (Ji @ D)
            out[(kind, "in", "se")] = np.sqrt((psi**2).sum()) / n
        out[(kind, "in", "Bfirth_model")] = D @ bf + 0.5 * np.trace(G @ Ji) + c
        out[(kind, "in", "Brsu_sand")] = D @ br + 0.5 * np.trace(G @ Vs) + c
        out[(kind, "in", "Bnoc")] = D @ br + 0.5 * np.trace(G @ Vs)
        out[(kind, "in", "Dbeta")] = D @ br
        out[(kind, "in", "trGV")] = 0.5 * np.trace(G @ Vs)
        out[(kind, "in", "c")] = c
        if kind == "att":
            h = a + (1 - a) * expit(x @ th) ** 2 / (1 - expit(x @ th)) ** 2
            Nn = h.mean(); cov = np.mean(h * a) - Nn * p
            out[(kind, "in", "share")] = (3 * Nn * (1 - p) / p**3 - 2 * (cov + Dn) / p**3) / n
        # cross-fit
        Tt = Bm = Bs = db = tg = 0.0
        hs = np.zeros(n); Dsum = 0.0; al2 = np.zeros(n); mech = np.zeros(n)
        for k in range(K):
            test = folds[k]
            train = np.concatenate([folds[j] for j in range(K) if j != k])
            thk = fit(x[train], a[train])
            T, D, G, Ji, Vs, bf, br, _, Dn = pieces(x, a, thk, train, test, n, kind, p)
            Tt += T
            if kind == "ate":
                gk = expit(x @ thk); al2[test] = (a / gk**2 + (1 - a) / (1 - gk) ** 2)[test]
                mech[train] += n * (x[train] * (a - gk)[train][:, None]) @ (Ji @ D)
            Bm += D @ bf + 0.5 * np.trace(G @ Ji)
            Bs += D @ br + 0.5 * np.trace(G @ Vs)
            db += D @ br
            tg += 0.5 * np.trace(G @ Vs)
            gk = expit(x[test] @ thk); hs[test] = a[test] + (1 - a[test]) * gk**2 / (1 - gk) ** 2
            Dsum += Dn * (n - len(test)) / n  # Cov(theta_k, p_hat) = e1 * (train share)/n
        out[(kind, "cf", "est")] = Tt
        if kind == "ate":
            psi = al2 - Tt + mech
            out[(kind, "cf", "se")] = np.sqrt((psi**2).sum()) / n
        out[(kind, "cf", "Bfirth_model")] = Bm
        out[(kind, "cf", "Brsu_sand")] = Bs
        out[(kind, "cf", "Dbeta")] = db
        out[(kind, "cf", "trGV")] = tg
        if kind == "att":
            Nn = hs.mean(); cov = np.mean(hs * a) - Nn * p
            out[(kind, "cf", "share")] = (3 * Nn * (1 - p) / p**3 - 2 * (cov + Dsum) / p**3) / n
    return out


rows = [one(rng_master, N) for _ in range(R)]
keys = rows[0].keys()
arr = {k: np.array([r[k] for r in rows]) for k in keys}
for kind, truth in (("ate", NU_ATE), ("att", NU_ATT)):
    for fit_ in ("in", "cf"):
        est = arr[(kind, fit_, "est")]
        mc = est.mean() - truth
        se = est.std(ddof=1) / np.sqrt(R)
        line = f"{kind} {fit_} n={N}: MC bias {mc:.4f} (+-{se:.4f}) sd {est.std():.4f} |"
        for name in ("Bfirth_model", "Brsu_sand", "Bnoc", "Dbeta", "trGV", "c", "share"):
            if (kind, fit_, name) in arr:
                b = arr[(kind, fit_, name)]
                line += f" {name} {b.mean():.4f}(sd {b.std():.4f})"
        bc = est - arr[(kind, fit_, "Brsu_sand")]
        line += f" | corrected bias {bc.mean() - truth:.4f} sd {bc.std():.4f}"
        if (kind, fit_, "share") in arr:
            bc2 = bc - arr[(kind, fit_, "share")]
            line += f" | +share corrected bias {bc2.mean() - truth:.4f}"
        if (kind, fit_, "se") in arr:
            se_ = arr[(kind, fit_, "se")]
            cov_raw = np.mean(np.abs(est - truth) <= 1.96 * se_)
            cov_bc = np.mean(np.abs(bc - truth) <= 1.96 * se_)
            line += f" | meanSE {se_.mean():.4f} SEratio raw {se_.mean()/est.std():.3f} bc {se_.mean()/bc.std():.3f} cov raw {cov_raw:.3f} bc {cov_bc:.3f}"
        print(line)
