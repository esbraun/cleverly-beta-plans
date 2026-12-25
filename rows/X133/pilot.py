"""X133 pilot: the third-order statistic, its jackknife variance, level at the boundary, power.

Run from anywhere with numpy, scipy and scikit-learn:
    python pilot.py exact            brute-force check of the closed forms
    python pilot.py level FROM TO    level cells of one fold's statistic at the null boundary
    python pilot.py power FROM TO    power cells of the combined rule on real cross-fits
Set OMP_NUM_THREADS=1 and OPENBLAS_NUM_THREADS=1. Four worker processes.
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.interpolate import BSpline
from scipy.stats import norm
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.neighbors import KNeighborsRegressor

ALPHA = 0.05


def critical(K):
    """The fold-wise critical value: one tail, split over K folds by the union bound."""
    return norm.isf(ALPHA / 2 / K)


def basis(X, q):
    """Additive dictionary with q columns per covariate: linear (q=1) or cubic B-splines (q>=3)."""
    if q == 1:
        return np.c_[np.ones(len(X)), np.sqrt(12) * (X - 0.5)]
    knots = np.r_[[0.0] * 4, np.arange(1, q - 2) / (q - 2), [1.0] * 4]
    cols = [np.ones(len(X))]
    for j in range(X.shape[1]):
        D = BSpline.design_matrix(np.clip(X[:, j], 0, 1 - 1e-12), knots, 3).toarray()
        cols += [np.sqrt(q) * (D[:, i] - 1 / (q + 1)) for i in range(q)]
    return np.column_stack(cols)


def third_order(Z, arms):
    """Estimate of the signed sum of arm biases, and its delete-one jackknife variance.

    arms holds (sign, A, a, c, S): a = A(b_hat - Y), c = A p_hat - 1, S the training-fold
    matrix E[A z z']. The estimate is the average over distinct i, j, l of
    sign * a_i z_i' [2 M - M A_l z_l z_l' M] z_j c_j, with M = S^{-1}.
    """
    n = len(Z)
    P = T = 0.0
    dP, dT = np.zeros(n), np.zeros(n)
    for s, A, a, c, S in arms:
        M = np.linalg.inv(S)
        X = Z @ M
        U, W = Z.T @ a, Z.T @ c
        G, C = (Z * A[:, None]).T @ Z, (Z * (a * c)[:, None]).T @ Z
        q = np.einsum("ij,ij->i", X, Z)
        XU, XW = X @ U, X @ W
        XGX = np.einsum("ij,ij->i", X @ G, X)
        XCX = np.einsum("ij,ij->i", X @ C, X)
        gw, gu = Z.T @ (A * c * q), Z.T @ (A * a * q)
        first = a * (X @ (G @ (M @ W)) - A * q * XW - c * XGX - X @ gw + 2 * A * c * q * q)
        second = c * (X @ (G @ (M @ U)) - A * q * XU - a * XGX - X @ gu + 2 * A * a * q * q)
        middle = A * ((XU - a * q) * (XW - c * q) - (XCX - a * c * q * q))
        P += s * (U @ M @ W - np.sum(a * c * q))
        dP += s * (a * XW + c * XU - 2 * a * c * q)
        T += s * middle.sum()
        dT += s * (first + second + middle)

    def scaled(pairs, triples, m):
        return 2 * pairs / (m * (m - 1)) - triples / (m * (m - 1) * (m - 2))

    left_out = scaled(P - dP, T - dT, n - 1)
    return scaled(P, T, n), (n - 1) / n * np.sum((left_out - left_out.mean()) ** 2)


def exact():
    rng = np.random.default_rng(0)
    n = 9
    Z, A1 = rng.normal(size=(n, 3)), (rng.random(n) < 0.6) * 1.0
    arms = [
        (s, A, A * rng.normal(size=n), rng.normal(size=n), np.eye(3) * r + 0.2)
        for s, A, r in ((1, A1, 1.0), (-1, 1 - A1, 1.4))
    ]

    def brute(ix):
        t = 0.0
        for s, A, a, c, S in arms:
            M = np.linalg.inv(S)
            for i in ix:
                for j in ix:
                    for l in ix:
                        if len({i, j, l}) == 3:
                            K = 2 * M - A[l] * M @ np.outer(Z[l], Z[l]) @ M
                            t += s * a[i] * c[j] * Z[i] @ K @ Z[j]
        m = len(ix)
        return t / (m * (m - 1) * (m - 2))

    lo = np.array([brute([i for i in range(n) if i != k]) for k in range(n)])
    print("brute ", brute(range(n)), (n - 1) / n * np.sum((lo - lo.mean()) ** 2))
    print("closed", *third_order(Z, arms))


def level_cell(a):
    kind, nv, K, q, d, delta, R, seed = a
    rng = np.random.default_rng([seed, nv, K, q, d, sum(map(ord, kind))])
    flip = -1.0 if kind.endswith("-") else 1.0  # a negative bias at the boundary
    kind = kind.rstrip("-")
    al = np.array([1.2, 1.2, -1.0, 0.8, 0.5] + [0.3] * 20)[:d]
    shift = {"rare": -2.9, "rare2": -2.2}.get(kind, 0.0)
    prop = lambda X: 1 / (1 + np.exp(-(shift + (X - 0.5) @ al)))
    b = lambda X: (X - 0.5) @ al[::-1]
    h = lambda X: np.sqrt(12) * (X[:, 0] - 0.5)  # in the span of the basis

    def draw(n):
        X = rng.random((n, d))
        if kind == "binary":
            X[:, 3:] = X[:, 3:] < np.array([0.5, 0.05] + [0.2] * 20)[: d - 3]
        return X

    def noise(n):
        if kind != "skew":
            return rng.normal(size=n)
        return (np.exp(1.2 * rng.normal(size=n)) - np.exp(0.72)) / np.sqrt(
            (np.exp(1.44) - 1) * np.exp(1.44)
        )

    dictionary = (
        (lambda X: np.c_[basis(X[:, :3], q), X[:, 3:]])
        if kind == "binary"
        else (lambda X: basis(X, q))
    )
    XM = draw(200000)
    g = prop(XM)
    se = np.sqrt(np.mean(1 / g) + b(XM).var()) / (nv * K) ** 0.5
    product = delta * se / np.mean(g * h(XM) ** 2)
    ratio = {"gerr": 20.0, "berr": 0.05}.get(kind, 1.0)
    tb, tp = (product / ratio) ** 0.5, (product * ratio) ** 0.5
    out = []
    for _ in range(R):
        X, Xt = draw(nv), draw(nv * (K - 1))
        g = prop(X)
        A = (rng.random(nv) < g) * 1.0
        Y = b(X) + noise(nv)
        At = (rng.random(len(Xt)) < prop(Xt)) * 1.0
        B, Bt = dictionary(X), dictionary(Xt)
        S = (Bt * At[:, None]).T @ Bt / len(Bt)
        arm = (1, A, A * (b(X) + flip * tb * h(X) - Y), A * (1 / g + tp * h(X)) - 1, S)
        t, V = third_order(B, [arm])
        out.append((flip * t / se, V**0.5 / se, B.shape[1]))
    return out, float(np.mean(prop(XM)))


LEVEL = [  # kind, fold size, folds, basis columns per covariate, covariates, delta, replicates
    ("plain", 250, 10, 1, 5, 0.75, 16000),
    ("plain", 500, 10, 4, 5, 0.75, 8000),
    ("plain", 1000, 5, 4, 5, 0.75, 8000),
    ("plain", 2500, 2, 4, 5, 0.75, 6000),
    ("plain", 5000, 10, 8, 5, 0.75, 1600),
    ("plain", 500, 10, 1, 20, 0.75, 8000),
    ("skew", 500, 10, 3, 2, 0.75, 16000),
    ("skew-", 500, 10, 3, 2, 0.75, 16000),
    ("skew-", 2500, 2, 7, 3, 0.75, 6000),
    ("binary", 500, 10, 4, 5, 0.75, 8000),
    ("gerr", 500, 10, 4, 5, 0.75, 8000),
    ("berr", 500, 10, 4, 5, 0.75, 8000),
    ("rare", 500, 10, 1, 5, 0.75, 16000),
    ("rare", 2500, 2, 1, 5, 0.75, 8000),
    ("rare", 2500, 2, 3, 2, 0.75, 16000),
    ("rare", 2500, 2, 7, 3, 0.75, 12000),
    ("rare-", 2500, 2, 7, 3, 0.75, 12000),
    ("rare2", 1000, 5, 9, 3, 0.75, 8000),
]


def law(n, rng, d=5):
    X = rng.random((n, d))
    C, wave = X - 0.5, 0.6 * np.sin(2 * np.pi * X[:, 3])
    g = 1 / (1 + np.exp(-(1.2 * C[:, 0] + 1.2 * C[:, 1] - C[:, 2] + wave)))
    b0 = 1.5 * C[:, 0] + C[:, 1] - C[:, 2] + wave + 0.5 * C[:, 4]
    b1 = b0 + 0.5 + 0.5 * C[:, 0]
    A = (rng.random(n) < g) * 1.0
    return X, A, np.where(A == 1, b1, b0) + rng.normal(size=n), g, b1, b0


def nuisances(learner, X, A, Y, tr, targets):
    n = tr.sum()
    F = lambda X: np.c_[X - 0.5, np.sin(2 * np.pi * X[:, 3])]
    if learner == "correct":
        design, gm, bm = F, LogisticRegression(C=1e6), lambda m: LinearRegression()
    elif learner.startswith("ridge"):
        c = float(learner[5:])
        design, gm, bm = F, LogisticRegression(C=1 / (c * n)), lambda m: Ridge(alpha=c * m)
    else:
        k = round(float(learner[3:]) * n**0.5)
        design, gm, bm = (lambda X: X), KNeighborsRegressor(k), lambda m: KNeighborsRegressor(k)
    gm.fit(design(X)[tr], A[tr])
    arms = [
        bm(int((tr & (A == a)).sum())).fit(design(X)[tr & (A == a)], Y[tr & (A == a)])
        for a in (1, 0)
    ]
    out = []
    for Q in targets:
        g = gm.predict(design(Q)) if learner[0] == "k" else gm.predict_proba(design(Q))[:, 1]
        out.append((np.clip(g, 0.025, 0.975), *(m.predict(design(Q)) for m in arms)))
    return out


def power_one(a):
    learner, n, K, q, seed = a
    rng = np.random.default_rng([seed, n, K])
    X, A, Y, *_ = law(n, rng)
    fold = rng.permutation(np.arange(n) % K)
    B = basis(X, q)
    M = 4000 if learner[0] == "k" else 20000
    XM, _, _, gM, b1M, b0M = law(M, rng)
    gh, h1, h0 = np.empty(n), np.empty(n), np.empty(n)
    cs = np.zeros(K)
    for v in range(K):
        te = fold == v
        (gh[te], h1[te], h0[te]), (g, m1, m0) = nuisances(learner, X, A, Y, ~te, [X[te], XM])
        for db, dp, lam in (
            (m1 - b1M, 1 / g - 1 / gM, gM),
            (m0 - b0M, 1 / (1 - g) - 1 / (1 - gM), 1 - gM),
        ):
            cs[v] += np.sqrt(np.mean(lam * db**2) * np.mean(lam * dp**2))
    ic = A / gh * (Y - h1) - (1 - A) / (1 - gh) * (Y - h0) + h1 - h0
    se = ic.std(ddof=1) / n**0.5
    e1 = np.sum(A / gh * (Y - h1)) / np.sum(A / gh**2)
    e0 = np.sum((1 - A) / (1 - gh) * (Y - h0)) / np.sum((1 - A) / (1 - gh) ** 2)
    tmle = np.mean(h1 + e1 / gh - h0 - e0 / (1 - gh)) - 0.5
    t, s, w = np.empty(K), np.empty(K), np.empty(K)
    for v in range(K):
        te, tr = fold == v, fold != v
        arms = []
        for sign, Aa, h, g in ((1, A, h1, gh), (-1, 1 - A, h0, 1 - gh)):
            S = (B[tr] * Aa[tr][:, None]).T @ B[tr] / tr.sum()
            arms.append((sign, Aa[te], Aa[te] * (h[te] - Y[te]), Aa[te] / g[te] - 1, S))
        t[v], V = third_order(B[te], arms)
        s[v], w[v] = V**0.5, te.mean()
    return tmle / se, w @ cs / se, w @ t / se, w @ s / se, np.sqrt(w**2 @ s**2) / se


POWER = [  # learner, n, folds, basis columns per covariate, replicates
    ("correct", 5000, 2, 4, 80),
    ("correct", 5000, 10, 4, 80),
    ("ridge0.02", 5000, 2, 4, 80),
    ("ridge0.02", 5000, 5, 4, 80),
    ("ridge0.02", 5000, 10, 4, 80),
    ("ridge0.05", 5000, 2, 4, 80),
    ("ridge0.05", 5000, 10, 4, 80),
    ("ridge0.1", 5000, 10, 4, 80),
    ("knn2", 5000, 2, 4, 80),
    ("knn4", 5000, 2, 4, 80),
    ("knn4", 5000, 5, 4, 80),
    ("knn4", 5000, 10, 4, 80),
    ("correct", 5000, 10, 1, 80),
    ("ridge0.05", 5000, 5, 1, 80),
    ("ridge0.05", 5000, 10, 1, 80),
    ("ridge0.1", 5000, 10, 1, 80),
    ("knn4", 5000, 10, 1, 80),
    ("correct", 50000, 10, 4, 24),
    ("ridge0.011", 50000, 2, 4, 24),
    ("ridge0.011", 50000, 10, 4, 24),
]


def main():
    mode = sys.argv[1]
    if mode == "exact":
        return exact()
    lo, hi = int(sys.argv[2]), int(sys.argv[3])
    with ProcessPoolExecutor(4) as pool:
        for cell in (LEVEL if mode == "level" else POWER)[lo:hi]:
            start = time.time()
            if mode == "level":
                *c, R = cell
                parts = list(pool.map(level_cell, [(*c, R // 4, s) for s in range(4)]))
                o = np.array(sum((p[0] for p in parts), []))
                m, k = c[1] * parts[0][1], o[0, 2]
                z = (o[:, 0] - c[5]) / o[:, 1]
                text = (
                    f"arm n {m:5.0f} k {k:3.0f} k log k/m {k * np.log(k) / m:.2f} "
                    f"budget {m / np.log(m) ** 2:4.0f} | median {np.median(o[:, 0]):.2f} "
                    f"| upper rate at .025 {np.mean(z > 1.96):.4f} "
                    f"at {ALPHA / 2 / c[2]:.4f} {np.mean(z > critical(c[2])):.4f}"
                )
            else:
                *c, R = cell
                o = np.array(list(pool.map(power_one, [(*c, s) for s in range(R)])))
                bias, cs, t, s, quad = o.T
                z = critical(c[2])
                rej = {d: np.mean(abs(t) - z * s > d) for d in (0.5, 0.75, 1.0)}
                qrej = np.mean(abs(t) - 1.96 * quad > 0.75)
                text = (
                    f"bias/se {bias.mean():5.2f} coverage {np.mean(abs(bias) < 1.96):.2f} "
                    f"CSBias/se {cs.mean():.2f} | threshold at .75 {0.75 + z * s.mean():.2f} "
                    f"| reject .5 {rej[0.5]:.2f} .75 {rej[0.75]:.2f} 1 {rej[1.0]:.2f} "
                    f"| independent folds, .75 {qrej:.2f}"
                )
            print(cell, text, f"{time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
