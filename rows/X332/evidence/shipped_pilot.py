"""X332: the shipped term (leave-two-folds-out rules, outcome model kept, not centred) at many draws.
python shipped_pilot.py OUT.csv SECONDS N P LAW FOLDS FIRST_SEED. Correct logistic model, known mechanism.
`exact` replaces the outcome model as well (the form for which the identity is exact).
none_mover, all_mover: whether result.contrast()'s interval (MOVER, three full variances) covers, and _curve the same with the curves' correlation."""
import os, sys, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "X331", "evidence"))
import numpy as np, pandas as pd
from scipy.special import expit, logit
from scipy.stats import norm
import regret_pilot as r

def newton(d, y, start):
    t = start.copy()
    for _ in range(30):
        q = expit(d @ t); s = np.linalg.solve((d * (q * (1 - q))[:, None]).T @ d, d.T @ (y - q)); t += s
        if np.abs(s).max() < 1e-8: break
    return t

def limits(p, v):
    s = 1.959964 * np.sqrt(v) / (p * (1 - p)); return expit(logit(p) - s), expit(logit(p) + s)

def mover(p1, v1, p0, v0, rho):
    (l1, u1), (l0, u0) = limits(p1, v1), limits(p0, v0); d = p1 - p0; rho = np.clip(rho, -1, 1)
    lo = (p1 - l1)**2 + (u0 - p0)**2 - 2 * rho * (p1 - l1) * (u0 - p0); hi = (u1 - p1)**2 + (p0 - l0)**2 - 2 * rho * (u1 - p1) * (p0 - l0)
    return d - np.sqrt(max(lo, 0)), d + np.sqrt(max(hi, 0))

def one(seed, n, p, law, V, test, tb, q00):
    rng = np.random.default_rng([3329, seed, n, p]); x = r.covariates(rng, n, p); g = r.g1(x); a = rng.binomial(1, g) * 1.; y = rng.binomial(1, r.q0(a, x, law)) * 1.; at = rng.permutation(n) % V
    b = r.basis(x, "main"); k = b.shape[1]; d = np.column_stack([b, a[:, None] * b]); rows = np.arange(n); full = newton(d, y, np.zeros(2 * k))
    T = np.column_stack([newton(d[at != v], y[at != v], full) for v in range(V)]); E0 = b @ T[:k]; E1 = E0 + b @ T[k:]; e0, e1 = E0[rows, at], E1[rows, at]; rule = (e1 > e0) * 1.
    parts = [r.mean_of(q, e0, e1, g, a, y, at, V) for q in (rule, 0 * rule, 0 * rule + 1)]
    cur = lambda q0, q1, z, m: np.where(z == 1, a[m] / g[m] * (y[m] - q1) + q1, (1 - a[m]) / (1 - g[m]) * (y[m] - q0) + q0)
    every = slice(None); D = cur(expit(e0), expit(e1), rule, every); D0 = cur(expit(e0), expit(e1), 0 * rule, every); D1 = cur(expit(e0), expit(e1), 0 * rule + 1, every)
    A, X = np.zeros((V, V)), np.zeros((V, V)); idx = [np.flatnonzero(at == v) for v in range(V)]
    for u in range(V):
        for v in range(u + 1, V):
            m = (at != u) & (at != v); t = newton(d[m], y[m], full)
            for s, o in ((v, u), (u, v)):
                i = idx[s]; z0 = b[i] @ t[:k]; z1 = z0 + b[i] @ t[k:]; z = z1 > z0
                A[s, o] = np.mean(D[i] - np.where(z, D1[i], D0[i])); X[s, o] = np.mean(D[i] - cur(expit(z0), expit(z1), z * 1., i))
    val = np.mean([np.mean(tb * (test @ c[k:] > 0)) for c in T.T]); B = expit(E1) - expit(E0); bb = B.mean(1); s = np.maximum(np.sqrt(((B - bb[:, None])**2).sum(1)), 1e-12)
    o = dict(law=law, learner="main", folds=V, n=n, p=p, seed=seed, raw=np.sum(A * A.T) / V**2, exact=np.sum(X * X.T) / V**2, regret=np.mean(np.maximum(tb, 0)) - val,
             reg=np.mean(np.abs(bb) * norm.cdf(-np.abs(bb) / s)), U=np.mean(2 * norm.cdf(-np.abs(bb) / s)))
    C = max(o["raw"], 0.); tgt = (q00 + val, val, val - tb.mean()); v1 = np.sum(parts[0][1]**2)
    for j, nm in enumerate(("value", "none", "all")):
        o[nm + "_err"] = parts[0][0] - (parts[j][0] if j else 0) - tgt[j]; vd = np.sum((parts[0][1] - (parts[j][1] if j else 0))**2); o[nm + "_var"] = vd
        if j:
            v0 = np.sum(parts[j][1]**2); add = C if vd > 1e-14 else 0.
            for tag, rho in (("", (v1 + v0 - vd) / (2 * np.sqrt((v1 + add) * v0))), ("_curve", (v1 + v0 - vd) / (2 * np.sqrt(v1 * v0)))):
                lo, hi = mover(parts[0][0], v1 + add, parts[j][0], v0, rho); o[nm + "_mover" + tag] = lo - 1e-9 <= tgt[j] <= hi + 1e-9
    return o

if __name__ == "__main__":
    f, sec, n, p, law, V, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], int(sys.argv[6]), int(sys.argv[7])
    if p == 2: w = (np.arange(4000) + .5) / 2000 - 1; test = np.concatenate([np.column_stack([1 + 0 * w, w, 0 * w + z]) for z in (0, 1)])
    else: test = r.basis(r.covariates(np.random.default_rng([332, n, p]), 20000, p), "main")
    q0 = r.q0(0., test[:, 1:], law); tb = r.q0(1., test[:, 1:], law) - q0; t0, q = time.time(), []
    while time.time() - t0 < sec: q.append(one(seed, n, p, law, V, test, tb, q0.mean())); seed += 1
    pd.DataFrame(q).to_csv(f, index=False)
