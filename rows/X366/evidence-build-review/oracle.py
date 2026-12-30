"""Fold-targeted ATE, ATT, ATC, PAR and variances against an implementation of its own.

Out-of-fold least squares and a constant propensity; one logistic update per arm and fold on the
rows of positive weight; the weighted plug-in over all rows; the weighted curve
itself, since the reported variance also carries the arm leverage factor.
PYTHONPATH=<tree>/src:<tree> python oracle.py
"""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from scipy.special import expit, logit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import random_partition
N, V, LO, HI = 200, 5, -5., 20.
worst = 0
for seed in range(12):
    rng = np.random.default_rng(100 + seed)
    lab = random_partition(N, V, seed=seed).assignment
    import pandas as pd
    W = rng.normal(size=N); A = (rng.random(N) < expit(W)) * 1.; Y = 5 + A * (1 + W ** 2) + W + rng.normal(size=N)
    w = rng.uniform(.5, 2, N) * (lab != seed % V); w = w / w.mean()
    r = TMLE(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), n_folds=V, random_state=seed,
             estimands=("ate", "att", "atc", "par"), targeting_scheme="fold", simultaneous=False, q_bounds=(LO, HI), g_bounds=(.01, .99), n_jobs=1, calibrate_propensity=False
             ).fit(pd.DataFrame(dict(Y=Y, A=A, W=W, wt=w)), outcome="Y", treatment="A", covariates=["W"], weights="wt")
    r = r.single() if hasattr(r, "single") else r
    got = np.concatenate([t for _, t in r.nuisance.folds]); assert len(got) == N
    y = (Y - LO) / (HI - LO); Q = np.zeros((N, 2)); g = np.zeros(N)
    for v in range(V):
        tr, te = lab != v, lab == v
        X = np.c_[np.ones(N), A, W]; s = np.sqrt(w[tr]); b = np.linalg.lstsq(X[tr] * s[:, None], Y[tr] * s, rcond=None)[0]
        for a in (0, 1): Q[te, a] = (np.c_[np.ones(te.sum()), np.full(te.sum(), a), W[te]] @ b - LO) / (HI - LO)
        g[te] = np.average(A[tr], weights=w[tr])
    Q = np.clip(Q, 1e-9, 1 - 1e-9); G = np.c_[1 - g, g]
    def target(H):   # H[i, a], solve sum w H (y - expit(logit Q + e H)) = 0 per arm and fold
        T = Q.copy()
        for v in range(V):
            for a in (0, 1):
                i = (lab == v) & (A == a) & (w > 0); j = lab == v
                if not i.any(): continue
                h = H[v][:, a]; e = 0.
                for _ in range(100):
                    p = expit(logit(Q[i, a]) + e * h[i]); f = np.sum(w[i] * h[i] * (y[i] - p)); d = np.sum(w[i] * h[i] ** 2 * p * (1 - p)); e += f / d
                    if abs(f / d) < 1e-14: break
                T[j, a] = expit(logit(Q[j, a]) + e * h[j])
        return T
    def joint(H):   # one coefficient per fold along H1 at A=1 and -H0 at A=0, as an ATT or ATC update has
        T = Q.copy()
        for v in range(V):
            i = (lab == v) & (w > 0); j = lab == v
            if not i.any(): continue
            C = np.c_[-H[v][:, 0], H[v][:, 1]]; q = np.where(A == 1, Q[:, 1], Q[:, 0]); h = np.where(A == 1, C[:, 1], C[:, 0]); e = 0.
            for _ in range(100):
                p = expit(logit(q[i]) + e * h[i]); s = np.sum(w[i] * h[i] * (y[i] - p)) / np.sum(w[i] * h[i] ** 2 * p * (1 - p)); e += s
                if abs(s) < 1e-14: break
            for a in (0, 1): T[j, a] = expit(logit(Q[j, a]) + e * C[j, a])
        return T
    k = HI - LO; one = [1 / G] * V; T = target(one); m = np.average(T, axis=0, weights=w); ybar = np.average(y, weights=w)
    aw = (A / g * (y - T[:, 1]), (1 - A) / (1 - g) * (y - T[:, 0]))
    want = {"ate": (m[1] - m[0], w * (aw[0] - aw[1] + T[:, 1] - T[:, 0] - (m[1] - m[0])))}
    want["par"] = (ybar - m[0], w * (y - ybar - aw[1] - T[:, 0] + m[0]))
    for name, c in (("att", 1), ("atc", 0)):
        H = []
        for v in range(V):
            t = (lab == v) & (w > 0); pc = np.average(A[t] == c, weights=w[t]) if t.any() else np.nan
            H.append(np.c_[G[:, c] / G[:, 0], G[:, c] / G[:, 1]] / pc)
        T = joint(H); D = T[:, 1] - T[:, 0]; pc = np.average(A == c, weights=w); psi = np.average(D[A == c], weights=w[A == c])
        res = (A * G[:, c] / G[:, 1] * (y - T[:, 1]) - (1 - A) * G[:, c] / G[:, 0] * (y - T[:, 0]))
        share = np.array([np.average(A[(lab == v) & (w > 0)] == c, weights=w[(lab == v) & (w > 0)]) if (w[lab == v] > 0).any() else 1. for v in lab])
        want[name] = (psi, w * (res / share + (A == c) * (D - psi) / pc))  # the residual part carries the fold's own arm share, as on main
    line = []
    for name, (psi, ic) in want.items():
        e = r.estimates[name]; dp = abs(e.psi - k * psi); dv = np.max(np.abs(np.asarray(e.influence_curve) - k * ic)); worst = max(worst, dp, dv); line.append(f"{name} {e.psi:.6f} d={dp:.1e} dcurve={dv:.1e}")
    print(seed, "; ".join(line), len(r.cv_targeting.fold_evaluated))
print("worst", worst)
