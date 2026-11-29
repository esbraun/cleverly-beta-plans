"""Planning probe 2: the ratio through one log-density sieve f(a, h) = b(a)' Theta z(h).

r(a, h) = moved(a) exp(f(a / FACTOR, h) - f(a, h)) / FACTOR + held(a).
criterion "stack": the stacked log loss (observed rows 0, policy rows 1).
criterion "mle":   the conditional likelihood of the observed dose, normalised by quadrature
                   over the training dose range.
Ridge penalty on Theta chosen on unit-grouped folds.
"""
import numpy as np
from scipy.optimize import minimize
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import SplineTransformer

CAP, FACTOR = 5.5, 1.25


class DensitySieve(ClassifierMixin, BaseEstimator):
    def __init__(self, criterion="stack", knots=7, lams=(1e-5, 1e-4, 1e-3, 1e-2, 1e-1),
                 folds=5, nstep=2, squares=True, nodes=120, one_se=False, hspline=0):
        self.criterion = criterion
        self.knots = knots
        self.lams = lams
        self.folds = folds
        self.nstep = nstep
        self.squares = squares
        self.nodes = nodes
        self.one_se = one_se
        self.hspline = hspline

    # ---- basis
    def _b(self, a):
        a = np.asarray(a, float).reshape(-1, 1)
        s = self.spline_.transform(a)[:, 1:]  # drop one column: the constant cancels
        c = (a - self.centre_) / self.spread_
        return np.column_stack([s, c, c**2]) / self.bscale_

    def _z(self, h):
        z = (h - self.mu_) / self.sd_
        parts = [np.ones((len(z), 1)), z]
        if self.hspline and self.cont_:
            zc = np.clip(z[:, self.cont_], -2.5, 2.5)
            sp = self.hs_.transform(zc)
            parts.append((sp - self.hs_mu_) / self.hs_sd_)
        elif self.squares and self.cont_:
            sq = z[:, self.cont_] ** 2
            parts.append(sq - 1.0)
        return np.column_stack(parts)

    def _setup(self, a, h):
        self.centre_, self.spread_ = a.mean(), a.std()
        lo, hi = np.quantile(a, [0.01, 0.99])
        inner = np.quantile(a, np.linspace(0, 1, self.knots)[1:-1])
        knots = np.r_[lo, inner[(inner > lo) & (inner < hi)], hi].reshape(-1, 1)
        self.spline_ = SplineTransformer(degree=3, knots=knots, extrapolation="linear",
                                         include_bias=True).fit(a.reshape(-1, 1))
        self.bscale_ = 1.0
        self.bscale_ = self._b(a).std(0) + 1e-9
        self.mu_, self.sd_ = h.mean(0), h.std(0) + 1e-12
        self.cont_ = [j for j in range(h.shape[1]) if len(np.unique(h[:, j])) > 2]
        self.range_ = (a.min(), a.max())
        if self.hspline and self.cont_:
            zc = np.clip(((h - self.mu_) / self.sd_)[:, self.cont_], -2.5, 2.5)
            self.hs_ = SplineTransformer(n_knots=self.hspline, degree=3, knots="quantile",
                                         include_bias=False).fit(zc)
            sp = self.hs_.transform(zc)
            self.hs_mu_, self.hs_sd_ = sp.mean(0), sp.std(0) + 1e-9

    # ---- stacked criterion
    def _stack_parts(self, a, h):
        return self._b(a / FACTOR) - self._b(a), self._z(h), (a <= CAP) * 1.0, (a * FACTOR > CAP) * 1.0

    def _stack_loss(self, theta, parts, y, lam):
        db, z, moved, held = parts
        Theta = theta.reshape(db.shape[1], z.shape[1])
        eta = np.clip(np.einsum("ik,kj,ij->i", db, Theta, z) - np.log(FACTOR), -40, 40)
        e = moved * np.exp(eta)
        r = np.clip(e + held, 1e-12, None)
        n = len(y)
        loss = np.sum(np.log1p(r) - y * np.log(r)) / n
        dr = (y / r - 1.0 / (1.0 + r)) * e
        grad = -(db * dr[:, None]).T @ z / n
        pen = Theta.copy()
        pen[:, 0] = 0.0 if False else Theta[:, 0]
        return loss + lam * np.sum(Theta**2), (grad + 2 * lam * Theta).ravel()

    # ---- likelihood criterion
    def _mle_parts(self, a, h):
        x, w = np.polynomial.legendre.leggauss(self.nodes)
        lo, hi = self.range_
        u = lo + 0.5 * (hi - lo) * (x + 1)
        return self._b(a), self._z(h), self._b(u), 0.5 * (hi - lo) * w

    def _mle_loss(self, theta, parts, lam):
        ba, z, bu, wu = parts
        Theta = theta.reshape(ba.shape[1], z.shape[1])
        m = z @ Theta.T  # (n, K)
        f_obs = np.sum(ba * m, axis=1)
        f_all = m @ bu.T  # (n, Q)
        top = f_all.max(axis=1, keepdims=True)
        dens = np.exp(f_all - top) * wu[None, :]
        norm = dens.sum(axis=1, keepdims=True)
        n = len(ba)
        loss = -np.sum(f_obs - top[:, 0] - np.log(norm[:, 0])) / n
        post = dens / norm
        grad = -(ba - post @ bu).T @ z / n
        return loss + lam * np.sum(Theta**2), (grad + 2 * lam * Theta).ravel()

    def _solve(self, kind, parts, y, lam, start):
        if kind == "stack":
            fun = lambda t: self._stack_loss(t, parts, y, lam)  # noqa: E731
        else:
            fun = lambda t: self._mle_loss(t, parts, lam)  # noqa: E731
        return minimize(fun, start, jac=True, method="L-BFGS-B", options={"maxiter": 800}).x

    def fit(self, X, y, sample_weight=None, groups=None):
        X, y = np.asarray(X, float), np.asarray(y, float)
        a, h = X[:, 0], X[:, 1 + self.nstep:]
        obs = y == 0
        self._setup(a[obs], h[obs])
        groups = np.arange(len(y)) if groups is None else np.asarray(groups)
        if self.criterion == "stack":
            rows = np.arange(len(y))
            parts = self._stack_parts(a, h)
        else:
            rows = np.flatnonzero(obs)
            parts = self._mle_parts(a[obs], h[obs])
        yy, gg = y[rows], groups[rows]
        size = parts[0].shape[1] * parts[1].shape[1]
        per_row = 2 if self.criterion == "stack" else 2

        def sub(idx):
            if self.criterion == "stack":
                return tuple(p[idx] for p in parts)
            return parts[0][idx], parts[1][idx], parts[2], parts[3]

        risks = np.zeros((self.folds, len(self.lams)))
        for f, (train, val) in enumerate(GroupKFold(self.folds).split(rows, yy, gg)):
            theta = np.zeros(size)
            for k in reversed(range(len(self.lams))):  # strongest penalty first, warm starts
                theta = self._solve(self.criterion, sub(train), yy[train], self.lams[k], theta)
                if self.criterion == "stack":
                    risks[f, k] = self._stack_loss(theta, sub(val), yy[val], 0.0)[0]
                else:
                    risks[f, k] = self._mle_loss(theta, sub(val), 0.0)[0]
        mean = risks.mean(0)
        best = int(np.argmin(mean))
        if self.one_se:
            se = risks.std(0, ddof=1)[best] / np.sqrt(self.folds)
            best = max(k for k in range(len(self.lams)) if mean[k] <= mean[best] + se)
        self.lam_ = self.lams[best]
        self.theta_ = self._solve(self.criterion, parts, yy, self.lam_, np.zeros(size))
        self.shape_ = (parts[0].shape[1], parts[1].shape[1])
        self.classes_ = np.array([0.0, 1.0])
        return self

    def ratio(self, X):
        X = np.asarray(X, float)
        a, h = X[:, 0], X[:, 1 + self.nstep:]
        db, z, moved, held = self._stack_parts(a, h)
        Theta = self.theta_.reshape(self.shape_)
        eta = np.clip(np.einsum("ik,kj,ij->i", db, Theta, z) - np.log(FACTOR), -40, 40)
        return moved * np.exp(eta) + held

    def predict_proba(self, X):
        r = self.ratio(X)
        p = r / (1 + r)
        return np.column_stack([1 - p, p])
