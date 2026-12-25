"""X332: the estimates of the between-fold covariance that need no further fit. Arguments as two_fold_pilot.py."""
import sys, time

from two_fold_pilot import *
from scipy.stats import norm

def one(args):
    seed, n, p, law, kind, V, test = args
    rng = np.random.default_rng([3322, seed, n, p])
    x = r.covariates(rng, n, p); g = r.g1(x)
    a = rng.binomial(1, g).astype(float); y = rng.binomial(1, r.q0(a, x, law)).astype(float)
    at = rng.permutation(n) % V
    b = r.basis(x, "main"); k = b.shape[1]; d = np.column_stack([b, a[:, None] * b])
    F = (lambda m: r.fit(d[m], y[m], 20.0 if kind == "ridge" else 1e-9)) if kind in ("main", "ridge") else (lambda m: bicfit(d[m], y[m], p, kind))
    B = [F(at != v) for v in range(V)]; T = np.column_stack(B)
    e0 = b @ T[:k]; e1 = e0 + b @ T[k:]
    blip = expit(e1) - expit(e0); rows = np.arange(n)
    rule = (blip[rows, at] > 0) * 1.0
    parts = [r.mean_of(q, e0[rows, at], e1[rows, at], g, a, y, at, V) for q in (rule, 0 * rule, 0 * rule + 1)]
    q0, q1 = expit(e0[rows, at]), expit(e1[rows, at])
    delta = a / g * (y - q1) + q1 - (1 - a) / (1 - g) * (y - q0) - q0
    bbar = blip.mean(1); ev = blip - bbar[:, None]; s = np.maximum(np.sqrt((ev ** 2).sum(1)), 1e-12)
    c = (V - 1) / (V - 2); own = ev[rows, at]
    ind = np.zeros((V, n)); ind[at, rows] = V / n
    size = np.bincount(at)
    R = np.zeros((V, V)); S = np.zeros((V, V)); K = norm.pdf(bbar / s) / s
    for u in range(V):
        bz = bbar + c * (own + ev[:, u])
        R[:, u] = np.bincount(at, (rule - (bz > 0)) * delta) / size
        S[:, u] = np.bincount(at, K * (blip[rows, at] - bz) * delta) / size
    for M in (R, S): np.fill_diagonal(M, 0)
    tb = r.q0(1.0, test[:, 1:], law) - r.q0(0.0, test[:, 1:], law); q00 = r.q0(0.0, test[:, 1:], law).mean()
    val = np.mean([np.mean(tb * (test @ t[k:] > 0)) for t in B])
    out = dict(law=law, learner=kind, folds=V, n=n, p=p, seed=seed, U=np.mean(2 * norm.cdf(-np.abs(bbar) / s)),
        raw=np.sum(R * R.T) / V**2, smooth=np.sum(S * S.T) / V**2, bound=np.sum(R * R) / V**2, sbound=np.sum(S * S) / V**2, reg=np.mean(s*0+np.abs(bbar) * norm.cdf(-np.abs(bbar) / s)))
    tgt = [q00 + val, val, val - tb.mean()]
    out["regret"] = np.mean(np.maximum(tb, 0)) - val
    for j, nm in enumerate(("value", "none", "all")):
        out[nm + "_err"] = parts[0][0] - (parts[j][0] if j else 0) - tgt[j]; out[nm + "_var"] = np.sum((parts[0][1] - (parts[j][1] if j else 0)) ** 2)
    out["all_tgt"] = tgt[2]; out["none_tgt"] = tgt[1]
    return out
if __name__ == "__main__":
    f, sec, jobs, n, p, law, kind = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
    V = int(sys.argv[8]) if len(sys.argv) > 8 else 10; seed = int(sys.argv[9]) if len(sys.argv) > 9 else 0
    if p == 2:
        w = (np.arange(4000) + .5) / 2000 - 1; test = np.concatenate([np.column_stack([1 + 0 * w, w, 0 * w + z]) for z in (0, 1)])
    else: test = r.basis(r.covariates(np.random.default_rng([332, n, p]), 20000, p), "main")
    t0, rows, sd = time.time(), [], seed
    while time.time() - t0 < sec:
        rows += [one((q, n, p, law, kind, V, test)) for q in range(sd, sd + 32)]; sd += 32
    pd.DataFrame(rows).to_csv(f, index=False)
