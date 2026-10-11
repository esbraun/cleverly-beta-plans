"""X21 planning probe: targeted IPTW (drtmle adaptive_iptw logic) on the DR-TMLE paper law.

Not evidence. Sizes the declared perturbation constant and the study budget.
"""

import sys

import numpy as np
from scipy.special import expit, logit

TOLG = 0.01


def logistic(y, X, offset=None, iters=50):
    X = np.asarray(X, float)
    off = np.zeros(len(y)) if offset is None else offset
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = expit(off + X @ b)
        W = p * (1 - p)
        grad = X.T @ (y - p)
        Hm = X.T @ (X * W[:, None])
        step = np.linalg.solve(Hm, grad)
        b = b + step
        if np.max(np.abs(step)) < 1e-12:
            break
    return b


def add_constant(X):
    X = np.asarray(X, float)
    if X.ndim == 1:
        X = X[:, None]
    return np.column_stack([np.ones(len(X)), X])


def draw(rng, n):
    w1 = rng.uniform(-2, 2, n)
    w2 = rng.binomial(1, 0.5, n).astype(float)
    lin = -w1 + 2 * w1 * w2
    a = rng.binomial(1, expit(lin)).astype(float)
    y = rng.binomial(1, expit(0.2 * a + lin)).astype(float)
    return w1, w2, a, y


def fit_g(w1, w2, a, kind, n, c):
    if kind == "wrong":
        X = add_constant(np.column_stack([w1, w2]))
    else:
        X = add_constant(np.column_stack([w1, w2, w1 * w2]))
    eta = X @ logistic(a, X)
    if kind == "rate":
        eta = eta + c * n ** (-1 / 3) * (1.0 + w2)
    return expit(eta)


def qr_fit(y, ia, g):
    rows = ia == 1
    X = add_constant(logit(np.clip(g, 1e-12, 1 - 1e-12)))
    return expit(X @ logistic(y[rows], X[rows]))


def fluct(ia, g, qr):
    H = qr / g
    off = logit(np.clip(g, TOLG, 1 - TOLG))
    eps = logistic(ia, H[:, None], offset=off)[0]
    p = expit(off + eps * H)
    p[p < TOLG] = TOLG
    return p


def one(rng, n, kind, c, max_iter=100, tol=1e-8):
    w1, w2, a, y = draw(rng, n)
    g1 = fit_g(w1, w2, a, kind, n, c)
    out = {}
    for arm in (0, 1):
        ia = (a == arm).astype(float)
        g = np.maximum(g1 if arm == 1 else 1 - g1, TOLG)
        psi0 = np.mean(ia * y / g)
        qr = qr_fit(y, ia, g)
        dg = qr / g * (ia - g)
        os_ = psi0 - dg.mean()
        Dos = ia * y / g - psi0 - dg
        gs, qrs = g, qr
        for _ in range(max_iter):
            gs = fluct(ia, gs, qrs)
            qrs = qr_fit(y, ia, gs)
            dgs = qrs / gs * (ia - gs)
            if abs(dgs.mean()) <= tol:
                break
        psit = np.mean(ia * y / gs)
        Dt = ia * y / gs - psit - dgs
        out[arm] = (psi0, os_, psit, Dos.std(ddof=1) / np.sqrt(n), Dt.std(ddof=1) / np.sqrt(n),
                    (ia * y / g - psi0).std(ddof=1) / np.sqrt(n))
    return out


def main():
    kind = sys.argv[1]
    c = float(sys.argv[2])
    n = int(sys.argv[3])
    reps = int(sys.argv[4])
    truth = {0: 0.4999, 1: 0.5380}
    rng = np.random.default_rng(int(sys.argv[5]) if len(sys.argv) > 5 else 7)
    res = {0: [], 1: []}
    for _ in range(reps):
        o = one(rng, n, kind, c)
        for arm in (0, 1):
            res[arm].append(o[arm])
    for arm in (0, 1):
        r = np.array(res[arm])
        t = truth[arm]
        sd = r[:, :3].std(axis=0, ddof=1)
        bias = r[:, :3].mean(axis=0) - t
        cov_t = np.mean(np.abs(r[:, 2] - t) <= 1.96 * r[:, 4])
        cov_os = np.mean(np.abs(r[:, 1] - t) <= 1.96 * r[:, 3])
        cov_naive = np.mean(np.abs(r[:, 0] - t) <= 1.96 * r[:, 5])
        print(f"{kind} c={c} n={n} arm={arm} bias(naive,os,tmle)={np.round(bias,4)} "
              f"sd={np.round(sd,4)} bias/sd={np.round(bias/sd,2)} "
              f"se_t/sd_t={r[:,4].mean()/sd[2]:.3f} cov_t={cov_t:.3f} cov_os={cov_os:.3f} "
              f"cov_naive_knownG_se={cov_naive:.3f}")


if __name__ == "__main__":
    main()
