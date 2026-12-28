"""A numpy copy of the cross-fitted learned two-node regimen, with the covariance between folds.

Law, learners and folds of ``tests/studies/_learned_regimen_law.py`` (binary arms, censoring after
each node). Every regression of all folds and all pairs of folds is solved in one batch.

    T_vu = P_v[D_v(d_v) - D(d_uv)],  C = sum_{u != v} w_v w_u T_vu T_uv,  variance = today's + max(0, C)

Forms of D(d_uv):
    exact   recursion of d_uv on the rows outside u and v, mechanism of fold v
    exactg  the same, with the mechanism refitted outside u and v as well
    kept    recursion of d_uv on the rows outside v (fold v's own training rows)
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.special import expit, logit
from scipy.stats import norm
import tests.studies._learned_regimen_law as L

L.GRID = np.linspace(-1.0, 1.0, 101)
L.MASS = np.full(101, 0.02); L.MASS[[0, -1]] /= 2.0; L.MASS *= 0.25
Z = 1.959963984540054


G1, G2, MAIN = L.G1, L.G2, L.Y_MAIN


def set_law(blip2=(0, 0, 0), blip1=(0, 0), l2a=0.0, g1=G1, g2=G2, main=MAIN):
    L.Y_BLIP2, L.Y_BLIP1, L.L2_MEAN = tuple(blip2), tuple(blip1), (0.5, 0.2, l2a)
    L.G1, L.G2, L.Y_MAIN = tuple(g1), tuple(g2), tuple(main)


def logistic(X, y, M, tol=1e-9, ridge=1e-6, start=None):
    """Weighted logistic fits, one per column of ``M``. ``y`` is (n,) or (n, J)."""
    n, p = X.shape
    J = M.shape[1]
    y = y[:, None] if y.ndim == 1 else y
    iu = [(a, b) for a in range(p) for b in range(a, p)]
    ZZ = np.stack([X[:, a] * X[:, b] for a, b in iu], 1)
    pen = np.full(p, ridge); pen[0] = 0.0
    B = np.zeros((p, J)) if start is None else np.tile(start[:, None], (1, J))
    H = np.empty((J, p, p))
    for _ in range(30):
        P = expit(X @ B)
        G = X.T @ (M * (y - P)) - pen[:, None] * B
        h = ZZ.T @ (M * P * (1 - P))
        for k, (a, b) in enumerate(iu):
            H[:, a, b] = H[:, b, a] = h[k]
        H[:, range(p), range(p)] += pen + 1e-10
        step = np.linalg.solve(H, G.T[:, :, None])[:, :, 0].T
        size = np.abs(step).max(0)
        step *= np.minimum(1.0, 5.0 / np.maximum(size, 1e-300))
        B = B + step
        if size.max() < tol:
            break
    return B


def least_squares(X, Y, M):
    """Least squares, one per column of ``M`` with target column of ``Y``."""
    p = X.shape[1]
    iu = [(a, b) for a in range(p) for b in range(a, p)]
    ZZ = np.stack([X[:, a] * X[:, b] for a, b in iu], 1)
    h = ZZ.T @ M
    H = np.empty((M.shape[1], p, p))
    for k, (a, b) in enumerate(iu):
        H[:, a, b] = H[:, b, a] = h[k]
    H[:, range(p), range(p)] += 1e-9
    return np.linalg.solve(H, (X.T @ (M * Y)).T[:, :, None])[:, :, 0].T


BASES = {
    "declared": lambda w1, w2: np.stack([np.ones_like(w1), w1, w1**2, w1**3, w2, w1 * w2, w1**2 * w2], 1),
    "linear": lambda w1, w2: np.stack([np.ones_like(w1), w1, w2], 1),
    "binary": lambda w1, w2: np.stack([np.ones_like(w1), w2], 1),
    "mean": lambda w1, w2: np.ones((len(w1), 1)),
}
SECOND = {
    "declared": lambda w1, w2, l2: np.stack([np.ones_like(w1), w1, w2, l2], 1),
    "binary": lambda w1, w2, l2: np.stack([np.ones_like(w1), w2], 1),
    "mean": lambda w1, w2, l2: np.ones((len(w1), 1)),
}


def select(X, y, M, solve, kind):
    """Coefficients of the intercept or of the full model, whichever has the smaller BIC (per column)."""
    full = solve(X, y, M)
    null = np.zeros_like(full); null[0] = solve(X[:, :1], y, M)[0]
    m = M.sum(0); out = []
    for B in (full, null):
        eta = X @ B; t = y[:, None] if y.ndim == 1 else y
        if kind == "logistic":
            loss = -2 * np.sum(M * (t * eta - np.logaddexp(0, eta)), 0)
        else:
            loss = m * np.log(np.maximum(np.sum(M * (t - eta) ** 2, 0) / m, 1e-300))
        out.append(loss)
    return np.where(out[0] + (X.shape[1] - 1) * np.log(m) < out[1], full, null)


def fit(frame, fold, V, node1="declared", node2="declared", truth=True, forms=("exact",), bic=False, known=False):
    n = len(frame)
    w1, w2 = frame.W1.to_numpy(), frame.W2.to_numpy()
    a1, c1 = frame.A1.to_numpy(), frame.C1.to_numpy() == 1
    a2 = np.nan_to_num(frame.A2.to_numpy()); l2 = np.nan_to_num(frame.L2.to_numpy())
    c2 = c1 & (frame.C2.to_numpy() == 1); y = np.nan_to_num(frame.Y.to_numpy())
    pairs = [(u, v) for u in range(V) for v in range(u + 1, V)]
    index = np.zeros((V, V), int)
    for k, (u, v) in enumerate(pairs):
        index[u, v] = index[v, u] = V + k
    S = np.ones((n, V + len(pairs)))              # training rows: folds first, then pairs
    for v in range(V):
        S[fold == v, v] = 0
    for k, (u, v) in enumerate(pairs):
        S[(fold == u) | (fold == v), V + k] = 0
    J = S.shape[1]
    X1, X2 = BASES[node1](w1, w2), SECOND[node2](w1, w2, l2)
    # ---- the rules
    d1 = np.zeros((n, J), bool); value = np.zeros((n, 2, J)); r2 = np.zeros((n, 2, J), bool)
    coef = {}
    for a in (0, 1):
        q = []
        for b in (0, 1):
            rows = c2 & (a1 == a) & (a2 == b)
            coef[a, b] = (select(X2[rows], y[rows], S[rows], logistic, "logistic") if bic
                          else logistic(X2[rows], y[rows], S[rows]))
            q.append(expit(X2 @ coef[a, b]))
        r2[:, a] = q[1] > q[0]
        target = np.where(r2[:, a], q[1], q[0])
        rows = c1 & (a1 == a)
        coef[a] = (select(X1[rows], target[rows], S[rows], least_squares, "squares") if bic
                   else least_squares(X1[rows], target[rows], S[rows]))
        value[:, a] = np.clip(X1 @ coef[a], 0, 1)
    d1 = value[:, 1] > value[:, 0]
    d2 = np.where(d1, r2[:, 1], r2[:, 0])
    # ---- the mechanism, each on S's columns
    one = np.ones(n)
    parts = [
        (np.ones(n, bool), np.stack([one, w1, w2], 1), a1),
        (np.ones(n, bool), np.stack([one, w1, w2, a1], 1), c1.astype(float)),
        (c1, np.stack([one, w1, w2, a1, l2], 1), a2),
        (c1, np.stack([one, w1, w2, a1, l2, a2], 1), c2.astype(float)),
    ]
    cols = J if "exactg" in forms else V
    P = []
    for rows, X, t in parts:
        P.append(expit(X @ logistic(X[rows], t[rows], S[rows][:, :cols])))
    if known:
        P = [np.tile(p[:, None], (1, cols)) for p in (L.g1(w1, w2), L.c1(w1), L.g2(l2, a1), L.c2(l2))]
    p1 = np.where(a1[:, None] == 1, P[0], 1 - P[0]) * P[1]
    p12 = p1 * np.where(a2[:, None] == 1, P[2], 1 - P[2]) * P[3]
    g1, g12 = np.clip(p1, 0.01, 1), np.clip(p12, 0.01, 1)

    def recursion(rule, train):
        """Untargeted Q2, Q1 of the rules in columns ``rule`` on training columns ``train``."""
        D1, D2 = d1[:, rule], d2[:, rule]
        F1 = c1[:, None] & ((a1[:, None] == 1) == D1)
        F2 = F1 & c2[:, None] & ((a2[:, None] == 1) == D2)
        St = S[:, train]
        B2 = logistic(X2[c2], y[c2], (St * F2)[c2])
        Q2 = expit(X2 @ B2)
        B1 = least_squares(X1[c1], Q2[c1], (St * F1)[c1])
        return F1, F2, Q2, np.clip(X1 @ B1, 0, 1)

    def curve(F1, F2, Q2, Q1, G1, G12):
        return F2 / G12 * (y[:, None] - Q2) + F1 / G1 * (Q2 - Q1) + Q1

    own = np.arange(V)
    F1, F2, Q2, Q1 = recursion(own, own)
    D = curve(F1, F2, Q2, Q1, g1[:, :V], g12[:, :V])
    at = (np.arange(n), fold)
    f1, f2, q2, q1, h1, h12 = (M[at] for M in (F1, F2, Q2, Q1, g1[:, :V], g12[:, :V]))
    # ---- the pooled targeting
    def tilt(offset, target, weight):
        o, e = logit(np.clip(offset, 1e-5, 1 - 1e-5)), 0.0
        for _ in range(50):
            p = expit(o + e)
            s = np.sum(weight * (target - p)) / np.sum(weight * p * (1 - p))
            e += s
            if abs(s) < 1e-12:
                break
        return expit(o + e)
    q2t = tilt(q2, y, f2 / h12); q1t = tilt(q1, q2t, f1 / h1)
    psi = q1t.mean()
    ic = f2 / h12 * (y - q2t) + f1 / h1 * (q2t - q1t) + q1t - psi
    out = {"psi": psi, "var": np.mean(ic**2) / n, "onestep": D[at].mean()}
    size = np.bincount(fold, minlength=V) / n
    ov = np.array([(v, u) for v in range(V) for u in range(V) if u != v])
    pc = index[ov[:, 0], ov[:, 1]]

    def add(name, value, base=D):
        T = np.zeros((V, V))
        for k, (v, u) in enumerate(ov):
            r = fold == v
            T[v, u] = size[v] * np.mean(base[r, v] - value(k, r, v))
        out[name] = np.sum(T * T.T); out[name + "_sq"] = np.sum(T * T)

    if "exact" in forms or "exactg" in forms:
        PF1, PF2, PQ2, PQ1 = recursion(np.arange(V, J), np.arange(V, J))
        if "exact" in forms:
            def val(k, r, v):
                j = pc[k] - V
                return PF2[r, j] / g12[r, v] * (y[r] - PQ2[r, j]) + PF1[r, j] / g1[r, v] * (PQ2[r, j] - PQ1[r, j]) + PQ1[r, j]
            add("exact", val)
        if "exactg" in forms:
            DP = curve(PF1, PF2, PQ2, PQ1, g1[:, V:], g12[:, V:])
            add("exactg", lambda k, r, v: DP[r, pc[k] - V])
    if "kept" in forms:
        KF1, KF2, KQ2, KQ1 = recursion(pc, ov[:, 0])
        def val(k, r, v):
            return KF2[r, k] / g12[r, v] * (y[r] - KQ2[r, k]) + KF1[r, k] / g1[r, v] * (KQ2[r, k] - KQ1[r, k]) + KQ1[r, k]
        add("kept", val)
    if truth:
        t = np.zeros(V); ov_ = np.zeros(V)
        for v in range(V):
            first, slope, off = {}, {}, {}
            for lev in L.W2_LEVELS:
                g = L.GRID; ll = np.full(g.size, lev); x = BASES[node1](g, ll)
                first[lev] = (np.clip(x @ coef[1][:, v], 0, 1) > np.clip(x @ coef[0][:, v], 0, 1)).astype(float)
                slope[lev], off[lev] = {}, {}
                for a in (0, 1):
                    d = coef[a, 1][:, v] - coef[a, 0][:, v]
                    if node2 != "declared":
                        slope[lev][float(a)] = 0.0
                        off[lev][float(a)] = np.full(g.size, d[0] + (d[1] * lev if len(d) > 1 else 0.0))
                    else:
                        slope[lev][float(a)] = d[3]; off[lev][float(a)] = d[0] + d[1] * g + d[2] * lev
            t[v], ov_[v] = L.rule_value(L.RulePair(first, slope, off))
        out["truth"] = float(size @ t); out["oracle"] = float(size @ ov_) / n
        out["shares"] = float(d1[at].mean())
    return out


def covers(psi, var, truth):
    se = np.sqrt(var); s = se / (psi * (1 - psi)); m = logit(psi)
    return (expit(m - Z * s) <= truth) & (truth <= expit(m + Z * s))
