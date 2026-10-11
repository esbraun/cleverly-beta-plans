"""X26 plan review probe: fixed-C ridge stack (binary and multinomial) vs an infinitesimal jackknife.

In-sample plug-in nu^2 for ate[2 vs 0] (multinomial) and att (binary), with weights normalised to
mean one. The curve uses the penalised reference-form score and Jacobian. The jackknife refits
sklearn with w_i (1 + eps), renormalises the weights, and polishes nothing. Also checks the
score root at sklearn's coefficients, and how far lbfgs at default tol sits from the root.
"""

import numpy as np
from scipy.special import expit, softmax
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng(7)


def multi_case(C, solver="newton-cg", tol=1e-14, n=300):
    w = rng.normal(size=(n, 2))
    logits = np.column_stack([np.zeros(n), 0.4 * w[:, 0] - 0.3 * w[:, 1], -0.3 * w[:, 0] + 0.5 * w[:, 1]])
    g = softmax(logits, axis=1)
    a = (rng.uniform(size=n)[:, None] > np.cumsum(g, axis=1)).sum(axis=1)
    wt = rng.uniform(0.5, 1.5, size=n)
    wt = wt / wt.mean()
    x = np.column_stack([np.ones(n), w])
    d = x.shape[1]
    K = 3

    def fit(weights):
        m = LogisticRegression(C=C, solver=solver, tol=tol, max_iter=10_000)
        m.fit(w, a, sample_weight=weights)
        beta = np.column_stack([m.intercept_, m.coef_])  # K x d symmetric
        theta = beta[1:] - beta[0]  # reference form, (K-1) x d
        return theta.reshape(-1)

    def probs(theta):
        t = np.vstack([np.zeros(d), theta.reshape(K - 1, d)])
        return softmax(x @ t.T, axis=1)

    def nu2(theta, weights):
        gg = probs(theta)
        ind = np.eye(K)[a]
        alpha = ind[:, 2] / gg[:, 2] - ind[:, 0] / gg[:, 0]
        return np.sum(weights * alpha**2) / np.sum(weights)

    # penalty matrix in reference form: (I - 11'/K) kron S, S = diag(0, 1, 1)
    S = np.diag([0.0] + [1.0] * (d - 1))
    P = np.kron(np.eye(K - 1) - np.ones((K - 1, K - 1)) / K, S)
    pen = 0.0 if np.isinf(C) else 1.0 / C

    theta = fit(wt)
    gg = probs(theta)
    ind = np.eye(K)[a]
    resid = (ind - gg)[:, 1:]
    score_rows = (wt[:, None, None] * resid[:, :, None] * x[:, None, :]).reshape(n, -1)
    pen_vec = pen * (P @ theta)
    root = score_rows.sum(0) - pen_vec
    H = np.zeros(((K - 1) * d, (K - 1) * d))
    for i in range(n):
        gm = gg[i, 1:]
        H += wt[i] * np.kron(np.diag(gm) - np.outer(gm, gm), np.outer(x[i], x[i]))
    Hp = H + pen * P
    se = np.sqrt(np.diag(np.linalg.inv(Hp)))
    step = np.linalg.solve(Hp, root)
    # D: derivative of nu2 in theta, numerically (independent of the closed form)
    h = 1e-6
    D = np.array([(nu2(theta + h * e, wt) - nu2(theta - h * e, wt)) / (2 * h) for e in np.eye(len(theta))])
    alpha = ind[:, 2] / gg[:, 2] - ind[:, 0] / gg[:, 0]
    v = nu2(theta, wt)
    # row estimating function with the penalty allocated by w_i / n (mean-one renormalisation)
    psi_rows = score_rows - (wt / n)[:, None] * pen_vec[None, :]
    curve = wt * (alpha**2 - v) + n * psi_rows @ np.linalg.solve(Hp, D)
    curve_noalloc = wt * (alpha**2 - v) + n * score_rows @ np.linalg.solve(Hp, D)
    out = []
    for i in range(5):
        eps = 1e-4
        vals = []
        for sgn in (1, -1):
            w2 = wt.copy()
            w2[i] *= 1 + sgn * eps
            w2 = w2 / w2.mean()
            vals.append(nu2(fit(w2), w2))
        ij = n * (vals[0] - vals[1]) / (2 * eps) / wt[i] * wt[i]
        out.append((curve[i], curve_noalloc[i], ij))
    return dict(C=C, max_std_step=float(np.max(np.abs(step) / se)), rows=out)


if __name__ == "__main__":
    for C in (np.inf, 1.0, 0.05):
        r = multi_case(C)
        print("C", C, "max |Newton step|/SE", f"{r['max_std_step']:.2e}")
        for c, c0, ij in r["rows"]:
            print(f"   curve {c: .8f}  no-alloc {c0: .8f}  IJ {ij: .8f}  rel {abs(c - ij) / abs(ij):.1e}")
    # lbfgs at the sklearn default tol: how far from the root, in SE units
    for n in (1000, 10000, 100000):
        r = multi_case(1.0, solver="lbfgs", tol=1e-4, n=n) if n <= 10000 else None
        if r:
            print("lbfgs default tol, n", n, "max |Newton step|/SE", f"{r['max_std_step']:.2e}")
