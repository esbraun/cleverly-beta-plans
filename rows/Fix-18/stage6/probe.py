"""Fix-18 planning probe (exploratory, not a declared study): node-2 ratio fits only.

Laws (none is law H or a normal mixture):
  P  the lognormal proxy of stage5/calprobe.py (history W, A1, L2)
  B  a scaled beta dose on [0, 6] whose two shapes move nonlinearly with a 5-column history
  G  a gamma dose (shape and rate move with the history), 5-column history
Policy: scale x1.25, held at its own dose when the move passes 5.5.
Design [A2, s_moved, s_held, H]; stacked observed (0) and policy (1) rows; unit folds.

usage: python probe.py LAW N REP0 REP1 OUT.jsonl
"""
import json
import sys
import time
import warnings

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, gammaln
from scipy.stats import norm
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler

from cleverly.learners.library import (
    DOSE_SECOND_ORDER_C, DoseSecondOrder, UnitGroupedLogisticCV, default_library)

CAP, FACTOR = 5.5, 1.25
NSTEP = 2


def policy(a):
    return np.where(a * FACTOR > CAP, a, a * FACTOR)


def ratio_from(g):
    def ratio(a):
        moved = g(a / FACTOR) / FACTOR * (a <= CAP)
        return moved / g(a) + (a * FACTOR > CAP)
    return ratio


def law_p(n, rep):
    rng = np.random.default_rng(20261129 + rep)
    w = rng.normal(size=n)
    a1 = np.exp(rng.normal(0.8 + 0.2 * w, 0.3))
    l2 = rng.binomial(1, expit(0.3 * w)).astype(float)
    m = 0.9 + 0.15 * w + 0.1 * a1 + 0.2 * l2
    s = 0.25 * np.exp(0.4 * l2 - 0.2 * w)
    a2 = np.exp(rng.normal(m, s))
    return a2, np.column_stack([w, a1, l2]), ratio_from(lambda a: norm.pdf(np.log(a), m, s) / a)


def _history(rng, n):
    w1 = rng.integers(0, 2, n).astype(float)
    w2 = rng.normal(size=n)
    w3 = rng.uniform(size=n)
    a1 = 6 * rng.beta(2.5, 2.5, n)
    l2 = rng.binomial(1, expit(-0.5 + 0.2 * a1 - 0.4 * w1)).astype(float)
    return w1, w2, w3, a1, l2


def law_b(n, rep):
    rng = np.random.default_rng(20261130 + rep)
    w1, w2, w3, a1, l2 = _history(rng, n)
    al = np.exp(1.0 + 0.4 * np.sin(1.5 * w2) + 0.12 * a1 - 0.3 * w1)
    be = np.exp(0.7 + 0.6 * w3 + 0.15 * w2**2 - 0.25 * l2)
    a2 = 6 * rng.beta(al, be)

    def g(a):
        x = np.clip(a / 6, 1e-300, 1 - 1e-16)
        logpdf = (gammaln(al + be) - gammaln(al) - gammaln(be)
                  + (al - 1) * np.log(x) + (be - 1) * np.log1p(-x))
        return np.exp(logpdf) / 6

    return a2, np.column_stack([w1, w2, w3, l2, a1]), ratio_from(g)


def law_g(n, rep):
    rng = np.random.default_rng(20261131 + rep)
    w1, w2, w3, a1, l2 = _history(rng, n)
    k = np.exp(1.2 + 0.5 * w3 + 0.3 * np.cos(2 * w2) + 0.3 * l2)
    mean = 2.2 + 0.25 * a1 + 0.5 * np.tanh(w2) * (1 - w1) + 0.4 * w1 * w3
    theta = mean / k
    a2 = rng.gamma(k, theta)

    def g(a):
        a = np.clip(a, 1e-300, None)
        return np.exp((k - 1) * np.log(a) - a / theta - gammaln(k) - k * np.log(theta))

    return a2, np.column_stack([w1, w2, w3, l2, a1]), ratio_from(g)


def law_k(n, rep, s2=0.45, base=3.9, seed=20261132):
    """Lognormal plus left-skewed Gumbel mixture, truncated to [0, 6]; thin upper tail."""
    from scipy.stats import gumbel_l, lognorm
    rng = np.random.default_rng(seed + rep)
    w1, w2, w3, a1, l2 = _history(rng, n)
    pi = expit(0.3 - 0.9 * w3 + 0.5 * w1)
    m1 = np.log(2.0) + 0.25 * np.sin(2 * w2) + 0.06 * a1
    s1 = 0.35 * np.exp(0.3 * w3)
    m2 = base + 0.35 * np.abs(w2) + 0.15 * a1 - 0.3 * w1
    c1, c2 = lognorm(s=s1, scale=np.exp(m1)), gumbel_l(loc=m2, scale=s2)
    mass1, mass2 = c1.cdf(6.0), c2.cdf(6.0) - c2.cdf(0.0)
    first = rng.uniform(size=n) < pi * mass1 / (pi * mass1 + (1 - pi) * mass2)
    u = rng.uniform(size=n)
    x1 = c1.ppf(u * mass1)
    x2 = c2.ppf(c2.cdf(0.0) + u * mass2)
    a2 = np.clip(np.where(first, x1, x2), 1e-9, 6.0)
    total = pi * mass1 + (1 - pi) * mass2

    def g(a):
        a = np.clip(a, 1e-12, None)
        return (pi * c1.pdf(a) + (1 - pi) * c2.pdf(a)) / total * (a <= 6.0)

    return a2, np.column_stack([w1, w2, w3, l2, a1]), ratio_from(g)


def law_j(n, rep):
    return law_k(n, rep, s2=S2J, base=BASEJ, seed=20261133)


def law_l(n, rep):
    return law_k(n, rep, s2=0.7, base=BASEL, seed=20261134)


BASEL = 4.2
S2J, BASEJ = 0.7, 3.5
LAWS = {"P": law_p, "B": law_b, "G": law_g, "K": law_k, "J": law_j, "L": law_l}


def design(a, h):
    return np.column_stack([a, (a <= CAP).astype(float), (a * FACTOR > CAP).astype(float), h])


# ------------------------------------------------------------------ candidates

class GroupedBoost(ClassifierMixin, BaseEstimator):
    """Histogram boosting whose number of iterations is chosen on unit-grouped folds."""

    def __init__(self, max_depth=2, learning_rate=0.05, max_iter=600, min_samples_leaf=40,
                 folds=3):
        self.max_depth = max_depth
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.min_samples_leaf = min_samples_leaf
        self.folds = folds

    def _make(self, iters):
        return HistGradientBoostingClassifier(
            max_iter=iters, learning_rate=self.learning_rate, max_depth=self.max_depth,
            max_leaf_nodes=None if self.max_depth else 31,
            min_samples_leaf=self.min_samples_leaf, early_stopping=False, random_state=0)

    def fit(self, X, y, sample_weight=None, groups=None):
        X, y = np.asarray(X, float), np.asarray(y)
        groups = np.arange(len(y)) if groups is None else np.asarray(groups)
        loss = np.zeros(self.max_iter + 1)
        for train, val in GroupKFold(self.folds).split(X, y, groups):
            model = self._make(self.max_iter).fit(X[train], y[train])
            for m, p in enumerate(model.staged_predict_proba(X[val])):
                q = np.clip(p[:, 1], 1e-9, 1 - 1e-9)
                loss[m + 1] += -np.sum(y[val] * np.log(q) + (1 - y[val]) * np.log(1 - q))
            loss[0] += len(val) * np.log(2.0)
        self.iters_ = int(np.argmin(loss))
        self.prior_ = float(y.mean())
        self.model_ = self._make(max(self.iters_, 1)).fit(X, y) if self.iters_ else None
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        if self.model_ is None:
            p = np.full(len(X), self.prior_)
            return np.column_stack([1 - p, p])
        return self.model_.predict_proba(np.asarray(X, float))


class StepSpline(ClassifierMixin, BaseEstimator):
    """Logistic regression on a dose spline crossed with the step cells and the history."""

    def __init__(self, knots=6, Cs=(0.01, 0.1, 1.0, 10.0), folds=3, nstep=NSTEP):
        self.knots = knots
        self.Cs = Cs
        self.folds = folds
        self.nstep = nstep

    def _features(self, X):
        X = np.asarray(X, float)
        a, steps, h = X[:, [0]], X[:, 1:1 + self.nstep], X[:, 1 + self.nstep:]
        b = self.spline_.transform(np.clip(a, self.lo_, self.hi_))
        z = (h - self.mu_) / self.sd_
        cont = z[:, self.cont_]
        zz = np.column_stack([z, cont**2])
        cells = np.column_stack([np.ones(len(X)), steps])
        parts = [zz]
        for c in range(cells.shape[1]):
            bc = b * cells[:, [c]]
            parts.append(bc)
            parts.extend(bc * zz[:, [j]] for j in range(zz.shape[1]))
        return np.hstack(parts)

    def fit(self, X, y, sample_weight=None, groups=None):
        X, y = np.asarray(X, float), np.asarray(y)
        h = X[:, 1 + self.nstep:]
        self.lo_, self.hi_ = np.quantile(X[:, 0], [0.005, 0.995])
        self.spline_ = SplineTransformer(n_knots=self.knots, degree=3, knots="quantile").fit(
            np.clip(X[:, [0]], self.lo_, self.hi_))
        self.mu_, self.sd_ = h.mean(0), h.std(0) + 1e-12
        self.cont_ = [j for j in range(h.shape[1]) if len(np.unique(h[:, j])) > 2]
        f = self._features(X)
        groups = np.arange(len(y)) if groups is None else np.asarray(groups)
        risk = np.zeros(len(self.Cs))
        for train, val in GroupKFold(self.folds).split(f, y, groups):
            for k, c in enumerate(self.Cs):
                m = self._model(c).fit(f[train], y[train])
                q = np.clip(m.predict_proba(f[val])[:, 1], 1e-9, 1 - 1e-9)
                risk[k] += -np.sum(y[val] * np.log(q) + (1 - y[val]) * np.log(1 - q))
        self.C_ = self.Cs[int(np.argmin(risk))]
        self.model_ = self._model(self.C_).fit(f, y)
        self.classes_ = self.model_.classes_
        return self

    @staticmethod
    def _model(c):
        return Pipeline([("scale", StandardScaler()),
                         ("model", LogisticRegression(C=c, max_iter=3000))])

    def predict_proba(self, X):
        return self.model_.predict_proba(self._features(X))


class DensityLink(ClassifierMixin, BaseEstimator):
    """The stacked label's odds written through one log density f(a, h) = theta' psi(a, h):
    r = moved(a) exp(f(a / FACTOR, h) - f(a, h)) / FACTOR + held(a), fitted by the stacked
    log loss with a ridge penalty chosen on unit-grouped folds."""

    def __init__(self, knots=7, lams=(1e-4, 1e-3, 1e-2, 1e-1), folds=3, nstep=NSTEP):
        self.knots = knots
        self.lams = lams
        self.folds = folds
        self.nstep = nstep

    def _psi(self, a, zz):
        b = self.spline_.transform(np.clip(a.reshape(-1, 1), self.lo_, self.hi_))
        b = np.column_stack([b, a, a**2]) if self.poly_ else b
        return np.hstack([b] + [b * zz[:, [j]] for j in range(zz.shape[1])])

    def _parts(self, X):
        X = np.asarray(X, float)
        a, h = X[:, 0], X[:, 1 + self.nstep:]
        z = (h - self.mu_) / self.sd_
        zz = np.column_stack([z, z[:, self.cont_] ** 2])
        delta = (self._psi(a / FACTOR, zz) - self._psi(a, zz)) / self.scale_
        return delta, (a <= CAP).astype(float), (a * FACTOR > CAP).astype(float)

    def _ratio(self, theta, parts):
        delta, moved, held = parts
        eta = np.clip(delta @ theta - np.log(FACTOR), -30, 30)
        return moved * np.exp(eta) + held, moved * np.exp(eta)

    def _solve(self, parts, y, lam, start):
        delta = parts[0]
        n = len(y)

        def objective(theta):
            r, e = self._ratio(theta, parts)
            r = np.clip(r, 1e-12, None)
            loss = np.sum(np.log1p(r) - y * np.log(r)) / n + lam * theta @ theta
            dr = y / r - 1.0 / (1.0 + r)
            grad = -(delta.T @ (dr * e)) / n + 2 * lam * theta
            return loss, grad

        return minimize(objective, start, jac=True, method="L-BFGS-B",
                        options={"maxiter": 500}).x

    def fit(self, X, y, sample_weight=None, groups=None):
        X, y = np.asarray(X, float), np.asarray(y, float)
        a, h = X[:, 0], X[:, 1 + self.nstep:]
        self.poly_ = True
        both = np.r_[a, a / FACTOR]
        self.lo_, self.hi_ = both.min(), both.max()
        self.spline_ = SplineTransformer(n_knots=self.knots, degree=3, knots="quantile").fit(
            both.reshape(-1, 1))
        self.mu_, self.sd_ = h.mean(0), h.std(0) + 1e-12
        self.cont_ = [j for j in range(h.shape[1]) if len(np.unique(h[:, j])) > 2]
        self.scale_ = 1.0
        delta = self._parts(X)[0]
        self.scale_ = delta.std(0) + 1e-9
        parts = self._parts(X)
        groups = np.arange(len(y)) if groups is None else np.asarray(groups)
        zero = np.zeros(parts[0].shape[1])
        risk = np.zeros(len(self.lams))
        for train, val in GroupKFold(self.folds).split(X, y, groups):
            ptrain = tuple(p[train] for p in parts)
            pval = tuple(p[val] for p in parts)
            theta = zero
            for k, lam in enumerate(self.lams):  # strongest penalty last is slower; warm start
                theta = self._solve(ptrain, y[train], lam, theta)
                r = np.clip(self._ratio(theta, pval)[0], 1e-12, None)
                risk[k] += np.sum(np.log1p(r) - y[val] * np.log(r))
        self.lam_ = self.lams[int(np.argmin(risk))]
        self.theta_ = self._solve(parts, y, self.lam_, zero)
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        r = np.clip(self._ratio(self.theta_, self._parts(X))[0], 0, 1e12)
        p = r / (1 + r)
        return np.column_stack([1 - p, p])


def candidates(dose_col=0):
    out = []
    for name, est in default_library("classification", random_state=0):
        out.append((name, UnitGroupedLogisticCV(est) if name == "lasso" else est))
    for level in DOSE_SECOND_ORDER_C:
        out.append((f"dso_c{level:g}", DoseSecondOrder((dose_col,), C=level)))
    out.append(("gb_d1", GroupedBoost(max_depth=1)))
    out.append(("gb_d2", GroupedBoost(max_depth=2)))
    out.append(("gb_d3", GroupedBoost(max_depth=3)))
    out.append(("stepspline", StepSpline()))
    out.append(("denslink", DensityLink()))
    from dens import DensitySieve
    out.append(("sieve_stack", DensitySieve("stack")))
    out.append(("sieve_mle", DensitySieve("mle")))
    out.append(("sieve_mle_hs", DensitySieve("mle", hspline=4)))
    out.append(("sieve_mle_k10", DensitySieve("mle", knots=10)))
    return out


GROUPED = {"lasso", "gb_d1", "gb_d2", "gb_d3", "stepspline", "denslink", "sieve_stack", "sieve_mle", "sieve_mle_hs", "sieve_mle_k10"}

STACKS = {
    "current": ["hist_gradient_boosting", "random_forest", "lasso"],
    "dose": ["hist_gradient_boosting", "random_forest", "lasso", "dso_c1", "dso_c100"],
    "dose+gb": ["hist_gradient_boosting", "random_forest", "lasso", "dso_c1", "dso_c100",
                "gb_d1", "gb_d2", "gb_d3"],
    "dose+gb+ss": ["hist_gradient_boosting", "random_forest", "lasso", "dso_c1", "dso_c100",
                   "gb_d1", "gb_d2", "gb_d3", "stepspline"],
    "dose+gb+dl": ["hist_gradient_boosting", "random_forest", "lasso", "dso_c1", "dso_c100",
                   "gb_d1", "gb_d2", "gb_d3", "denslink"],
    "all": None,
}


def simplex(loss, k):
    res = minimize(loss, np.full(k, 1 / k), method="SLSQP", bounds=[(0, 1)] * k,
                   constraints=({"type": "eq", "fun": lambda v: v.sum() - 1},))
    v = np.clip(res.x, 0, None)
    return v / v.sum()


def odds(p):
    p = np.clip(p, 1e-9, 1 - 1e-12)
    return p / (1 - p)


def readings(r_hat, truth):
    return dict(mse=float(np.mean((r_hat - truth) ** 2)),
                second=float(np.mean(r_hat**2) / np.mean(truth**2)),
                max=float(r_hat.max()))


def main():
    law, n, rep0, rep1, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    only = sys.argv[6].split(",") if len(sys.argv) > 6 else None
    for rep in range(rep0, rep1):
        a, h, ratio = LAWS[law](n, rep)
        x, px = design(a, h), design(policy(a), h)
        truth = ratio(a)
        lib = [(k, e) for k, e in candidates() if only is None or k in only]
        names = [k for k, _ in lib]
        p_obs, p_pol = np.zeros((n, len(lib))), np.zeros((n, len(lib)))
        secs = np.zeros(len(lib))
        extra = {k: [] for k in names}
        for train, test in KFold(5, shuffle=True, random_state=0).split(x):
            xs = np.vstack([x[train], px[train]])
            ys = np.r_[np.zeros(train.size), np.ones(train.size)]
            units = np.r_[train, train]
            for k, (name, est) in enumerate(lib):
                t0 = time.process_time()
                model = clone(est)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    if name in GROUPED:
                        model.fit(xs, ys, groups=units)
                    else:
                        model.fit(xs, ys)
                secs[k] += time.process_time() - t0
                for attr in ("iters_", "C_", "lam_"):
                    if hasattr(model, attr):
                        extra[name].append(float(getattr(model, attr)))
                p_obs[test, k] = model.predict_proba(x[test])[:, 1]
                p_pol[test, k] = model.predict_proba(px[test])[:, 1]
        y = np.r_[np.zeros(n), np.ones(n)]
        pooled = np.vstack([p_obs, p_pol])
        row = dict(law=law, n=n, replicate=rep, names=names, truth_max=float(truth.max()),
                   truth_second=float(np.mean(truth**2)), secs=secs.tolist(), extra=extra,
                   members={}, stacks={})
        tp = truth / (1 + truth)
        tpp = ratio(policy(a))
        tpp = tpp / (1 + tpp)
        row["bayes_risk"] = float(-0.5 * (np.mean(np.log(1 - tp)) + np.mean(np.log(tpp))))
        for k, name in enumerate(names):
            q = np.clip(pooled[:, k], 1e-9, 1 - 1e-9)
            row["members"][name] = dict(readings(odds(p_obs[:, k]), truth),
                                        risk=float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))))
        for stack, members in STACKS.items():
            cols = list(range(len(names))) if members is None else [
                names.index(m) for m in members if m in names]
            if members is not None and len(cols) != len(members):
                continue
            sub = pooled[:, cols]

            def logloss(v, sub=sub):
                q = np.clip(sub @ v, 1e-9, 1 - 1e-9)
                return -np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))

            w = simplex(logloss, len(cols))
            row["stacks"][stack] = dict(readings(odds(p_obs[:, cols] @ w), truth),
                                        weights=[round(float(v), 3) for v in w])
        np.savez_compressed(out.replace(".jsonl", f"_{law}_{n}_{rep}.npz"), p_obs=p_obs, p_pol=p_pol,
                            truth=truth, truth_pol=ratio(policy(a)), a=a, names=np.array(names))
        with open(out, "a") as fh:
            fh.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
