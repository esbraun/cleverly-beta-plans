"""M1: events that arrive in whole clusters, 1-nearest-neighbour fits and the true model. B1: label of the noisy law through the public estimator, and of the same law with a propensity model that omits the covariate."""
import numpy as np, pandas as pd, warnings
from rules import *
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly.estimators.tmle import TMLE
class Fixed(ClassifierMixin, BaseEstimator):
    def __init__(self, d=0., half=False): self.d = d; self.half = half
    def fit(self, X, y, sample_weight=None): self.classes_ = np.array([0., 1.]); self.n_features_in_ = np.shape(X)[1]; return self
    def predict_proba(self, X): X = np.asarray(X, float); w = X[:, [j for j in range(X.shape[1]) if X[:, j].max() > 1.5][0]] - 1; p = np.full(len(X), .5) if self.half else np.where(w > 0, 1 - self.d, self.d); return np.c_[1 - p, p]
    def predict(self, X): return (self.predict_proba(X)[:, 1] > .5) * 1.
for n, d in ((20000, 5e-5), (20000, 2e-4), (20000, 5e-4)):
    for rule in ("now", "plan"):
        o = []
        for s in range(12):
            q = np.random.default_rng(s); w = (q.random(n) < .5) * 1.; a = (q.random(n) < .1 + .8 * w) * 1.; y = (q.random(n) < np.where(w > 0, 1 - d, d)) * 1.
            PAIR[:] = (5e-4, 1 - 5e-4) if rule == "now" else plan_pair(y, [a == 0, a == 1])
            f = TMLE(outcome_learner=Fixed(d), treatment_learner=Fixed(half=True), n_folds=2, random_state=1).fit(pd.DataFrame(dict(Y=y, A=a, W=w + 1)), outcome="Y", treatment="A", covariates=["W"]).single()["ate"]
            o.append((f.psi / f.std_error, f.support.label == "supported"))
        o = np.array(o); print(f"public TMLE noise {d:g} n={n} {rule}: ate/SE mean {o[:,0].mean():.1f}, covered {np.mean(abs(o[:,0])<1.96):.2f}, read supported {o[:,1].mean():.2f}", flush=True)
R = ("now", "plan", "tiny", "start"); m = 20
for n, p1 in ((20000, .004),):
    Z, V, E = [], [], []
    for s in range(50):
        q = np.random.default_rng(s); c = np.repeat(np.arange(n // m), m); x = np.clip(q.normal(size=n // m), -3, 3)[c]; a = np.repeat((q.random(n // m) < expit(x[::m])) * 1., m); p = np.minimum(np.where(a > 0, p1, .05) * np.exp(.9 * x - .4), .9)
        y = np.repeat((q.random(n // m) < p[::m]) * 1., m); W = np.c_[x, q.normal(size=(n, 2))]; f = q.permutation(n // m)[c] % 2; X = np.c_[3 * a, W]; Q = np.zeros((n, 2))
        if y[a == 1].sum() == 0: continue
        for k in (0, 1):
            mk = KNeighborsClassifier(1).fit(X[f != k], y[f != k])
            for b in (0, 1): Q[f == k, b] = mk.predict_proba(np.c_[np.full((f == k).sum(), 3 * b), W[f == k]])[:, -1]
        E.append(y[a == 1].sum() / m); Z.append([fit(y, a, Q, np.clip(expit(x), .02, .98), k) for k in R])
        t = np.c_[np.minimum(.05 * np.exp(.9 * x - .4), .9), np.minimum(p1 * np.exp(.9 * x - .4), .9)]; V.append([fit(y, a, t, np.full(n, .5), k) for k in R])
    x0 = np.clip(np.random.default_rng(5).normal(size=4 * 10**6), -3, 3); T = [np.minimum(v * np.exp(.9 * x0 - .4), .9).mean() for v in (.05, p1)]; T.append(T[1] - T[0])
    print("clusters of 20 with one shared outcome, about", np.mean(E), "event clusters in arm 1; the SEs shown ignore clusters"); print(" 1-NN"); table(Z, T, R); print(" true model, wrong propensity"); table(V, T, R)
