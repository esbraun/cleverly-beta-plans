"""Riesz-loss density-ratio learners behind the classifier interface (Fix-18 Stage 5 prototype).

The stacked design of the classifier route holds the observed rows (label 0) and the policy rows
(label 1), each with the unit's history. For the ratio r = g^d / g,
    r = argmin_f  E_P[f(A, H)^2] - 2 E_P[f(d(A), H)],
and the empirical loss on the stack is sum_{y=0} f(x)^2 / n0 - 2 sum_{y=1} f(x) / n1 (weighted).
For a linear sieve f = phi(x)' beta with ridge penalty lam the minimiser is closed form,
    beta = (G + lam I)^{-1} m,  G = Phi0' W0 Phi0 / sum W0,  m = Phi1' W1 1 / sum W1.
predict_proba returns u = r / (1 + r), with r floored at FLOOR, so the route's odds u / (1 - u)
give back r. lam is chosen by K-fold cross-validated Riesz loss over units (rows i and i + n/2
of the stack are one unit's two copies)."""
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin

FLOOR = 1e-6


def _spline(a, knots):
    """Truncated-power cubic spline basis in the dose (natural: linear beyond the end knots)."""
    a = a[:, None]
    k = np.asarray(knots)[None, :]
    def d(t):
        return (np.clip(a - t, 0, None) ** 3 - np.clip(a - k[:, -1:], 0, None) ** 3) / (k[:, -1:] - t)
    base = [a]
    for j in range(k.shape[1] - 2):
        base.append(d(k[:, j:j + 1]) - d(k[:, -2:-1]))
    return np.hstack(base)


class RieszRatio(BaseEstimator, ClassifierMixin):
    """basis: "targeted" = {1, a, a^2, h, a h, a^2 h}; "spline" = {1, s(a), h, s(a) h}."""

    def __init__(self, basis="spline", n_knots=6, lams=(1e-4, 1e-3, 1e-2, 1e-1), cv=5):
        self.basis = basis
        self.n_knots = n_knots
        self.lams = lams
        self.cv = cv

    def _phi(self, X):
        X = np.asarray(X, dtype=float)
        a, h = X[:, 0], X[:, 1:]
        if self.basis == "targeted":
            s = np.column_stack([a, a ** 2])
        else:
            s = _spline(a, self.knots_)
        hs = (h - self.h_mean_) / self.h_sd_
        ss = (s - self.s_mean_) / self.s_sd_ if hasattr(self, "s_mean_") else s
        return np.hstack([np.ones((len(a), 1)), ss, hs] + [ss[:, [j]] * hs for j in range(ss.shape[1])])

    @staticmethod
    def _solve(P0, w0, P1, w1, lam):
        G = (P0 * w0[:, None]).T @ P0 / w0.sum()
        m = (P1 * w1[:, None]).sum(0) / w1.sum()
        return np.linalg.solve(G + lam * np.eye(G.shape[0]), m)

    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, dtype=float); y = np.asarray(y)
        w = np.ones(len(y)) if sample_weight is None else np.asarray(sample_weight, float)
        a0 = X[y == 0, 0]
        self.knots_ = np.quantile(a0, np.linspace(0.02, 0.98, self.n_knots))
        h = X[:, 1:]
        self.h_mean_, self.h_sd_ = h.mean(0), np.where(h.std(0) > 0, h.std(0), 1.0)
        s = np.column_stack([X[:, 0], X[:, 0] ** 2]) if self.basis == "targeted" else _spline(X[:, 0], self.knots_)
        self.s_mean_, self.s_sd_ = s.mean(0), np.where(s.std(0) > 0, s.std(0), 1.0)
        P = self._phi(X)
        i0, i1 = np.flatnonzero(y == 0), np.flatnonzero(y == 1)
        # units: the k-th label-0 row and the k-th label-1 row are one unit's copies
        fold = np.random.default_rng(0).integers(0, self.cv, len(i0))
        loss = []
        for lam in self.lams:
            tot = 0.0
            for k in range(self.cv):
                tr, te = fold != k, fold == k
                b = self._solve(P[i0[tr]], w[i0[tr]], P[i1[tr]], w[i1[tr]], lam)
                r0, r1 = P[i0[te]] @ b, P[i1[te]] @ b
                tot += np.average(r0 ** 2, weights=w[i0[te]]) - 2 * np.average(r1, weights=w[i1[te]])
            loss.append(tot)
        self.lam_ = self.lams[int(np.argmin(loss))]
        self.beta_ = self._solve(P[i0], w[i0], P[i1], w[i1], self.lam_)
        self.classes_ = np.array([0, 1])
        return self

    def predict_proba(self, X):
        r = np.clip(self._phi(X) @ self.beta_, FLOOR, None)
        u = r / (1.0 + r)
        return np.column_stack([1 - u, u])
