"""Prototype of check C (joint over arms, by SVD), on the challenge's examples and the study's draws. python joint.py (from a cleverly-tmle checkout)"""
import sys, types; sys.path.insert(0, ".")
import numpy as np
from cleverly.longitudinal import _estimand_kinds as L
from tests.studies import few_cluster_point_laws as laws
S = types.SimpleNamespace
def between(X, c, joint):
    n = len(X); size = np.bincount(c).astype(float)
    for M in ([X.reshape(n, -1)] if joint else [X[:, k] for k in range(X.shape[1])]):
        Z = M - M.mean(0); sd = np.sqrt((Z**2).mean(0)); keep = sd > 1e-9 * np.maximum(1, abs(M).max(0))
        if not keep.any(): continue
        U, s, _ = np.linalg.svd(Z[:, keep] / sd[keep], full_matrices=False)
        U = U[:, s > 1e-8 * s[0]]
        mean = np.stack([np.bincount(c, weights=u) for u in U.T], 1) / size[:, None]
        if np.linalg.svd(U - mean[c], compute_uv=False)[-1] ** 2 < 1e-9: return True
    return False
def read(X, c):
    m = S(design=X, weights=np.ones(X.shape[:2])); d = S(weights=np.ones(len(X)), cluster=c)
    return dict(now=L._between_cluster_term(X, d), svd=between(X, c, False), joint=between(X, c, True), shares=np.round(L._cluster_shares(m, d), 3).tolist())
def msm(f): return np.stack([np.stack(f(a), 1) for a in (0., 1.)], 1)
r = np.random.default_rng(1); c = np.repeat(np.arange(32), 40); n = len(c); o = np.ones(n)
s = np.where(c % 2, 1., -1.); W = r.normal(size=n); W2 = r.normal(size=n)
for b in (1, 1e-4, 3e-5, 1e-5): print("W, W + b site, b =", b, read(msm(lambda a: (o, a*o, W, W + b*s)), c))
V = s + .01*(c == 0)*W
for name, f in {"row V": lambda a: (o, a*o, W, a*W), "shifted, scaled V": lambda a: (o, a*o, 1e4+1e-3*W, a*(1e4+1e-3*W)), "two row covariates": lambda a: (o, a*o, W, W2),
  "site V": lambda a: (o, a*o, s, a*s), "site V, noise in one site": lambda a: (o, a*o, V, a*V), "W + a site": lambda a: (o, a*o, W+a*.1*s, a*(W+a*.1*s)),
  "six sites": lambda a: (o, a*o, o*(c < 6), a*(c < 6))}.items(): print(name, read(msm(f), c))
print("study draws: joint fires, share of draws where each msm coefficient, and the slope of (1, W1), is below .75")
for law in ("equal10", "unequal_informative"):
    for J in (9, 15, 20, 30, 39):
        hit = 0; low = []
        for k in range(1000):
            d = laws.draw(law, J, 9339000 + k); w = d.W1.to_numpy(); q = np.unique(d.cluster, return_inverse=True)[1]; o = np.ones(len(w))
            D = S(weights=o, cluster=q); X = msm(lambda a: (o, a*o, w, a*w)); hit += between(X, q, True)
            low.append(np.r_[L._cluster_shares(S(design=X, weights=np.ones((len(w), 2))), D), L._cluster_shares(S(design=np.stack([o, w], 1)[:, None], weights=np.ones((len(w), 1))), D)] < .75)
        print(f"{law:20s}{J:3d} joint {hit}", np.mean(low, 0).round(3), flush=True)
