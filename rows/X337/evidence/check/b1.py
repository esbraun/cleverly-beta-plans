"""B1. (a) exact cells through the public estimator; (b) the same law with outcome noise d at both ends; (c) a smooth law with a fitted, misspecified propensity."""
import sys, numpy as np, pandas as pd
from rules import *
from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, ClassifierMixin
mode = sys.argv[1]
class Fixed(ClassifierMixin, BaseEstimator):
    def __init__(self, half=False): self.half = half
    def fit(self, X, y, sample_weight=None): self.classes_ = np.array([0., 1.]); self.n_features_in_ = np.shape(X)[1]; return self
    def predict_proba(self, X):
        X = np.asarray(X, float); p = np.full(len(X), .5) if self.half else X[:, W_COL[0]]; return np.c_[1 - p, p]
    def predict(self, X): return (self.predict_proba(X)[:, 1] > .5) * 1.
W_COL = [1]
if mode == "exact":
    from cleverly.estimators.tmle import TMLE
    for n in (2000, 20000, 200000):
        k = n // 20; w = np.repeat([0., 0., 1., 1.], [9 * k, k, k, 9 * k]); a = np.repeat([0., 1., 0., 1.], [9 * k, k, k, 9 * k])
        d = pd.DataFrame(dict(Y=w, A=a, W=w))
        for rule in ("now", "plan", "tiny"):
            PAIR[:] = {"now": (5e-4, 1 - 5e-4), "tiny": (1e-9, 1 - 1e-9)}.get(rule) or plan_pair(w, [a == 0, a == 1])
            for col in (0, 1):
                W_COL[0] = col
                f = TMLE(outcome_learner=Fixed(), treatment_learner=Fixed(True), n_folds=2, random_state=1).fit(d, outcome="Y", treatment="A", covariates=["W"]).single()
                if abs(f["ey1"].psi - .5) < .1: break
            e = f["ate"]; se = getattr(e, "se", None) or e.std_error; print(n, rule, "floor %.3g" % PAIR[0], "ate %.6g se %.3g ratio %.1f" % (e.psi, se, e.psi / se), "ey1 %.6f" % f["ey1"].psi, "support", getattr(e, "support", None), flush=True)
        print(n, "carried logits, interior rule:", np.round(fit(w, a, np.c_[w, w], np.full(n, .5), "interior"), 7), "start", np.round(fit(w, a, np.c_[w, w], np.full(n, .5), "start"), 7))
elif mode == "noise":
    for n, R in ((2000, 400), (20000, 150), (200000, 20)):
        for d in (0., 5e-5, 2e-4, 1e-3):
            Z = []
            for s in range(R):
                q = np.random.default_rng(s); w = (q.random(n) < .5) * 1.; a = (q.random(n) < .1 + .8 * w) * 1.; p = np.where(w > 0, 1 - d, d); y = (q.random(n) < p) * 1.
                Z.append([fit(y, a, np.c_[p, p], np.full(n, .5), k) for k in RULES])
            print(f"noise {d:g} n={n} R={R}"); table(Z, [.5, .5, 0.])
else:
    # outcome driven by a strong covariate; the propensity depends on tanh and a square, the fitted one is a main-terms logistic model
    q = np.random.default_rng(1)
    def law(q, n, k):
        w = q.normal(size=n); x = q.normal(size=n); g = expit(1.5 * np.tanh(2 * w) + .8 * (x * x - 1)); p = lambda a: expit(k * (w + .3 * x) + .3 * a); return w, x, g, p
    for k in (4., 8., 14.):
        w, x, g, p = law(np.random.default_rng(99), 4 * 10**6, k); T = [p(0).mean(), p(1).mean(), (p(1) - p(0)).mean()]
        for n, R in ((2000, 400), (20000, 150)):
            for how in ("true Q", "fitted Q"):
                Z = []
                for s in range(R):
                    q = np.random.default_rng(s); w, x, g, p = law(q, n, k); a = (q.random(n) < g) * 1.; y = (q.random(n) < p(a)) * 1.; X = np.c_[w, x]
                    G = np.clip(LogisticRegression(C=1e6).fit(X, a).predict_proba(X)[:, 1], .02, .98)
                    if how == "true Q": Q = np.c_[p(0), p(1)]
                    else:
                        m = LogisticRegression(C=1e6, max_iter=1000).fit(np.c_[a, X], y); Q = np.c_[m.predict_proba(np.c_[0 * a, X])[:, 1], m.predict_proba(np.c_[0 * a + 1, X])[:, 1]]
                    Z.append([fit(y, a, Q, G, kk) for kk in RULES])
                print(f"smooth k={k:g} n={n} R={R} {how}; share under .0005: {np.mean(p(0)<5e-4):.2f}"); table(Z, T)
