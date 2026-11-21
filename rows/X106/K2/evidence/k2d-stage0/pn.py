"""K2d stage-0 prototype: proximal Newton with a weighted-Gram QP on a working set."""
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L

TARGET = 1e-14
MAX_ITER = 100
STATS = {"iters": 0, "grams": 0, "sweeps": 0, "objective": 0}


def _state(problem, intercept, coef):
    """eta-derived pieces: probabilities (n, K) or p1 (n,), and the full gradients."""
    z, w, n = problem.z, problem.w, problem.n
    if problem.binary:
        m = intercept[1] - intercept[0] + z @ (coef[:, 1] - coef[:, 0])
        p1 = expit(m)
        r = w * (p1 - problem.y[:, 1]) / n
        return p1, np.array([r.sum()]), (z.T @ r)[:, None]
    eta = intercept + z @ coef
    prob = L._probabilities(eta)
    r = w[:, None] * (prob - problem.y) / n
    return prob, r.sum(axis=0), z.T @ r


def _kkt(g0, g, coef, lam):
    vals = [np.max(np.abs(g0))]
    nz = coef != 0.0
    if nz.any():
        vals.append(np.max(np.abs(g[nz] + lam * np.sign(coef[nz]))))
    if (~nz).any():
        vals.append(np.max(np.maximum(np.abs(g[~nz]) - lam, 0.0)))
    return float(max(vals))


def _objective(problem, intercept, coef, lam):
    STATS["objective"] += 1
    return problem.objective(intercept, coef, lam)


def _gram(problem, state, cols):
    """Hessian over [intercepts, coef[cols]] (binary: one class; multinomial: all K)."""
    z, w, n = problem.z, problem.w, problem.n
    STATS["grams"] += 1
    if problem.binary:
        p1 = state
        v = w * np.clip(p1 * (1 - p1), 0.0, None) / n
        d = np.empty((n, 1 + len(cols)))
        d[:, 0] = 1.0
        d[:, 1:] = z[:, cols]
        dv = d * np.sqrt(v)[:, None]
        return dv.T @ dv
    prob = state
    K = problem.n_classes
    d = np.empty((n, 1 + len(cols)))
    d[:, 0] = 1.0
    d[:, 1:] = z[:, cols]
    m = d.shape[1]
    H = np.empty((K * m, K * m))
    for k in range(K):
        for l in range(k, K):
            c = prob[:, k] * ((k == l) - prob[:, l])
            blk = (d * (w * c / n)[:, None]).T @ d
            H[k * m:(k + 1) * m, l * m:(l + 1) * m] = blk
            H[l * m:(l + 1) * m, k * m:(k + 1) * m] = blk.T
    return H


def _qp(H, g, x0, pen, lam, tol):
    """min g'd + d'Hd/2 + lam*sum(|x0+d| over pen) by cyclic CD on H; returns d."""
    m = g.size
    d = np.zeros(m)
    u = np.zeros(m)
    diag = np.diag(H).copy()
    idx = [i for i in range(m) if diag[i] > 0]
    sq = np.sqrt(diag)
    for sweep in range(10_000):
        STATS["sweeps"] += 1
        big = 0.0
        for i in idx:
            gi = g[i] + u[i]
            old = x0[i] + d[i]
            if pen[i]:
                t = old - gi / diag[i]
                th = lam / diag[i]
                new = t - th if t > th else (t + th if t < -th else 0.0)
            else:
                new = old - gi / diag[i]
            step = new - old
            if step != 0.0:
                d[i] += step
                u += H[:, i] * step
                s = abs(step) * sq[i]
                if s > big:
                    big = s
        if big < tol:
            break
    return d


def solve(problem, intercept, coef, lam, prev_lam=None, prev_grad=None):
    """Return (intercept, coef, kkt) at penalty lam, warm-started."""
    K = problem.n_classes
    classes = [1] if problem.binary else list(range(K))
    intercept = intercept.copy()
    coef = coef.copy()
    state, g0, g = _state(problem, intercept, coef)
    gfull = g if problem.binary else g
    # Working set: active plus the sequential strong rule.
    cg = coef[:, 1:2] if problem.binary else coef
    if prev_lam is None:
        thr = lam
    else:
        thr = 2 * lam - prev_lam
    work = np.flatnonzero((cg != 0).any(axis=1) | (np.abs(gfull) >= thr).any(axis=1))
    current = _objective(problem, intercept, coef, lam)
    kkt = _kkt(g0 if not problem.binary else g0, gfull, cg, lam)
    best = kkt
    for it in range(MAX_ITER):
        STATS["iters"] += 1
        if kkt <= TARGET:
            break
        cols = list(work)
        H = _gram(problem, state, cols)
        m = 1 + len(cols)
        if problem.binary:
            gv = np.concatenate([g0, g[cols, 0]])
            x0 = np.concatenate([[0.0], coef[cols, 1]])
            pen = np.array([False] + [True] * len(cols))
        else:
            gv = np.concatenate([np.concatenate([[g0[k]], g[cols, k]]) for k in range(K)])
            x0 = np.concatenate([np.concatenate([[0.0], coef[cols, k]]) for k in range(K)])
            pen = np.array(([False] + [True] * len(cols)) * K)
        d = _qp(H, gv, x0, pen, lam, max(1e-3 * kkt, 1e-17))
        step = 1.0
        while True:
            ni, nc = intercept.copy(), coef.copy()
            if problem.binary:
                ni[1] += step * d[0]
                nc[cols, 1] = x0[1:] + step * d[1:]
            else:
                for k in range(K):
                    ni[k] += step * d[k * m]
                    nc[cols, k] = x0[k * m + 1:(k + 1) * m] + step * d[k * m + 1:(k + 1) * m]
            val = _objective(problem, ni, nc, lam)
            if val <= current + 64 * np.finfo(float).eps * max(1.0, abs(current)) or step < 1e-12:
                break
            step *= 0.5
        if step < 1e-12:
            break
        intercept, coef, current = ni, nc, val
        state, g0, g = _state(problem, intercept, coef)
        cg = coef[:, 1:2] if problem.binary else coef
        newkkt = _kkt(g0, g, cg, lam)
        viol = np.flatnonzero((np.abs(g) > lam).any(axis=1) | (cg != 0).any(axis=1))
        work = np.union1d(work, viol)
        if newkkt >= kkt and newkkt <= L.KKT_TOLERANCE:
            kkt = newkkt
            break
        kkt = newkkt
    return intercept, coef, kkt


def path(x, y, weights, lambdas, classes=None):
    grid = L.check_penalty_grid(lambdas)
    labels = np.asarray(y)
    order = np.unique(labels) if classes is None else np.asarray(classes)
    codes = np.searchsorted(order, labels).astype(np.int64)
    w = np.ones(labels.size) if weights is None else np.asarray(weights, float)
    problem = L._Problem(np.asarray(x, float), codes, w, order.size)
    intercept, coef = problem.null_start()
    ng = problem.null_gradient()
    out = []
    prev = None
    for lam in grid:
        lam = float(lam)
        if lam > 0 and ng <= lam:
            out.append((lam, None, None, problem.kkt(*problem.null_start(), lam)))
            prev = lam
            continue
        if lam == 0.0:
            i0, c0, ok = L._mle(problem)
            out.append((lam, i0, c0, problem.kkt(i0, c0, 0.0)))
            continue
        intercept, coef, k = solve(problem, intercept, coef, lam, prev)
        out.append((lam, intercept.copy(), coef.copy(), problem.kkt(intercept, coef, lam)))
        prev = lam
    return problem, out
