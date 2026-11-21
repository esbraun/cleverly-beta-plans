"""K2d stage-0 prototype v2: pn.py plus fused evaluations, syrk Gram, cached working design."""
import numpy as np
from scipy.linalg.blas import dsyrk
from cleverly.learners import _l1_logistic as L

TARGET = 1e-14
MAX_ITER = 100
STATS = {"iters": 0, "grams": 0, "sweeps": 0, "objective": 0}
EPS64 = 64 * np.finfo(float).eps


class Eval:
    """Loss, probabilities and gradients at one point, from one linear predictor."""

    def __init__(self, problem, intercept, coef, lam):
        STATS["objective"] += 1
        z, w, n = problem.z, problem.w, problem.n
        self.intercept, self.coef = intercept, coef
        if problem.binary:
            m = z @ coef[:, 1]
            m += intercept[1]
            e = np.exp(-np.abs(m))
            loss = np.maximum(m, 0.0) + np.log1p(e) - problem.y[:, 1] * m
            self.value = float(w @ loss) / n + lam * float(np.abs(coef[:, 1]).sum())
            self._m, self._e = m, e
        else:
            eta = z @ coef
            eta += intercept
            top = eta.max(axis=1)
            ex = np.exp(eta - top[:, None])
            s = ex.sum(axis=1)
            lse = top + np.log(s)
            loss = lse - (problem.y * eta).sum(axis=1)
            self.value = float(w @ loss) / n + lam * float(np.abs(coef).sum())
            self._ex, self._s = ex, s
        self.problem = problem
        self.grad = None

    def finish(self):
        """Probabilities and gradients (only for an accepted point)."""
        pr = self.problem
        z, w, n = pr.z, pr.w, pr.n
        if pr.binary:
            m, e = self._m, self._e
            p1 = np.where(m >= 0, 1.0 / (1.0 + e), e / (1.0 + e))
            self.prob = p1
            r = w * (p1 - pr.y[:, 1]) / n
            self.g0 = np.array([r.sum()])
            self.g = (r @ z)[:, None]
        else:
            prob = self._ex / self._s[:, None]
            self.prob = prob
            r = w[:, None] * (prob - pr.y) / n
            self.g0 = r.sum(axis=0)
            self.g = z.T @ r
        cg = self.coef[:, 1:2] if pr.binary else self.coef
        self.cg = cg
        lam = self.lam
        vals = [np.max(np.abs(self.g0))]
        nz = cg != 0.0
        if nz.any():
            vals.append(np.max(np.abs(self.g[nz] + lam * np.sign(cg[nz]))))
        if (~nz).any():
            vals.append(np.max(np.maximum(np.abs(self.g[~nz]) - lam, 0.0)))
        self.kkt = float(max(vals))
        return self


def _evaluate(problem, intercept, coef, lam):
    ev = Eval(problem, intercept, coef, lam)
    ev.lam = lam
    return ev


def _gram(problem, ev, zw):
    """Hessian over [intercepts, working coefficients]; zw is the F-ordered working design."""
    w, n = problem.w, problem.n
    STATS["grams"] += 1
    if problem.binary:
        p1 = ev.prob
        v = w * (p1 * (1 - p1)) / n
        s = np.sqrt(v)
        m = 1 + zw.shape[1]
        a = np.empty((n, m), order="F")
        a[:, 0] = s
        np.multiply(zw, s[:, None], out=a[:, 1:])
        H = dsyrk(1.0, a, trans=1, lower=0)
        return np.triu(H) + np.triu(H, 1).T
    prob = ev.prob
    K = problem.n_classes
    d = np.empty((n, 1 + zw.shape[1]), order="F")
    d[:, 0] = 1.0
    d[:, 1:] = zw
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
    """CD sweeps; after each sweep from the second on, try the sign-fixed Newton solve on the
    nonzero set and keep it when it is sign-consistent and optimal for the zeros."""
    m = g.size
    d = np.zeros(m)
    u = np.zeros(m)
    diag = np.diag(H).copy()
    idx = [i for i in range(m) if diag[i] > 0]
    sq = np.sqrt(diag)
    lamv = np.where(pen, lam, 0.0)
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
        if sweep >= 1:
            x = x0 + d
            free = (~pen) | (x != 0.0)
            sgn = np.sign(x)
            rhs = -(g[free] + lamv[free] * sgn[free]) - (H[np.ix_(free, ~free)] @ (-x0[~free]))
            # unknowns: new values y_free = x0_free + d_free; zeros fixed at 0 (d = -x0)
            dz = -x0[~free]
            hf = H[np.ix_(free, free)]
            sol = np.linalg.lstsq(hf, rhs + hf @ x0[free] * 0.0, rcond=None)[0]
            dfree = sol
            y = x0[free] + dfree
            if np.all((~pen[free]) | (np.sign(y) == sgn[free])):
                dd = d.copy()
                dd[free] = dfree
                dd[~free] = dz
                grad = g + H @ dd
                zero = ~free
                if not zero.any() or np.max(np.abs(grad[zero]) - lam) <= tol:
                    STATS.setdefault("newton", 0)
                    STATS["newton"] += 1
                    return dd
    return d


def solve(problem, ev, lam, prev_lam=None):
    K = problem.n_classes
    if ev.lam != lam:
        ev = _evaluate(problem, ev.intercept, ev.coef, lam).finish()
    thr = lam if prev_lam is None else 2 * lam - prev_lam
    work = np.flatnonzero((ev.cg != 0).any(axis=1) | (np.abs(ev.g) >= thr).any(axis=1))
    zw = None
    zw_cols = None
    for it in range(MAX_ITER):
        STATS["iters"] += 1
        if ev.kkt <= TARGET:
            break
        cols = work
        if zw_cols is None or not np.array_equal(zw_cols, cols):
            zw = np.asfortranarray(problem.z[:, cols])
            zw_cols = cols
        H = _gram(problem, ev, zw)
        mm = 1 + len(cols)
        intercept, coef = ev.intercept, ev.coef
        if problem.binary:
            gv = np.concatenate([ev.g0, ev.g[cols, 0]])
            x0 = np.concatenate([[0.0], coef[cols, 1]])
            pen = np.array([False] + [True] * len(cols))
        else:
            gv = np.concatenate([np.concatenate([[ev.g0[k]], ev.g[cols, k]]) for k in range(K)])
            x0 = np.concatenate([np.concatenate([[0.0], coef[cols, k]]) for k in range(K)])
            pen = np.array(([False] + [True] * len(cols)) * K)
        d = _qp(H, gv, x0, pen, lam, max(1e-3 * ev.kkt, 1e-17))
        step = 1.0
        while True:
            ni, nc = intercept.copy(), coef.copy()
            if problem.binary:
                ni[1] += step * d[0]
                nc[cols, 1] = x0[1:] + step * d[1:]
            else:
                for k in range(K):
                    ni[k] += step * d[k * mm]
                    nc[cols, k] = x0[k * mm + 1:(k + 1) * mm] + step * d[k * mm + 1:(k + 1) * mm]
            trial = _evaluate(problem, ni, nc, lam)
            if trial.value <= ev.value + EPS64 * max(1.0, abs(ev.value)) or step < 1e-12:
                break
            step *= 0.5
        if step < 1e-12:
            break
        trial.finish()
        old = ev.kkt
        ev = trial
        viol = np.flatnonzero((np.abs(ev.g) > lam).any(axis=1) | (ev.cg != 0).any(axis=1))
        work = np.union1d(work, viol)
        if ev.kkt >= old and ev.kkt <= L.KKT_TOLERANCE:
            break
    return ev


def path(x, y, weights, lambdas, classes=None):
    grid = L.check_penalty_grid(lambdas)
    labels = np.asarray(y)
    order = np.unique(labels) if classes is None else np.asarray(classes)
    codes = np.searchsorted(order, labels).astype(np.int64)
    w = np.ones(labels.size) if weights is None else np.asarray(weights, float)
    problem = L._Problem(np.asarray(x, float), codes, w, order.size)
    intercept, coef = problem.null_start()
    ng = problem.null_gradient()
    ev = None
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
        if ev is None:
            ev = _evaluate(problem, intercept, coef, lam).finish()
        ev = solve(problem, ev, lam, prev)
        out.append((lam, ev.intercept.copy(), ev.coef.copy(), ev.kkt))
        prev = lam
    return problem, out
