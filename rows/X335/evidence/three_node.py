"""The three-node copy: law, learners and folds of ``_learned_regimen_k3_law`` in numpy.

Same term as regimen_copy (forms ``exact``, ``exactg`` and ``kept``). The value of each fold's rules is summed
over (W2, L2, L3) and a grid of W1. Arguments: name, seconds, processes, offset, folder.
"""
import os, sys, time, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regimen_copy as R
import numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.special import expit, logit
import tests.studies._learned_regimen_k3_law as K3

Z5, Z4, Z3 = (0,) * 5, (0,) * 4, (0,) * 3
STUDY = dict(Y_BLIP3=K3.Y_BLIP3, Y_BLIP2=K3.Y_BLIP2, Y_BLIP1=K3.Y_BLIP1, L2_LOGIT=K3.L2_LOGIT, L3_LOGIT=K3.L3_LOGIT)
FLAT = dict(L2_LOGIT=(0.4, 0.3, 0), L3_LOGIT=(-0.2, 0.5, 0.6, 0, 0))
LAWS = {
    "study3": STUDY,
    "null3": dict(Y_BLIP3=Z5, Y_BLIP2=Z4, Y_BLIP1=Z3, **FLAT),
    "const05_3": dict(Y_BLIP3=(.05, 0, 0, 0, 0), Y_BLIP2=(.05, 0, 0, 0), Y_BLIP1=(.05, 0, 0), **FLAT),
}
G = np.linspace(-1, 1, 101); M = np.full(101, .02); M[[0, -1]] /= 2; M *= .25
GRID = np.array([(w1, w2, l2, l3) for w1 in G for w2 in (0., 1.) for l2 in (0., 1.) for l3 in (0., 1.)])
MASS = np.repeat(M, 8)


def one(job):
    name, seed = job
    for k, v in LAWS[name].items():
        setattr(K3, k, v)
    n, V, K = 3200, 10, 3
    rng = np.random.default_rng([seed, 3353]); fold = rng.permutation(np.arange(n) % V)
    f = K3.draw(n, seed)
    W = np.nan_to_num(f[["W1", "W2", "L2", "L3"]].to_numpy()); y = np.nan_to_num(f.Y.to_numpy())
    A = np.nan_to_num(f[["A1", "A2", "A3"]].to_numpy())
    C = np.cumprod((f[["C1", "C2", "C3"]] == 1).to_numpy(), 1).astype(bool)
    allW = np.vstack([W, GRID]); m = len(allW)
    pairs = [(u, v) for u in range(V) for v in range(u + 1, V)]
    index = np.zeros((V, V), int); S = np.ones((n, V + len(pairs)))
    for v in range(V): S[fold == v, v] = 0
    for k, (u, v) in enumerate(pairs):
        index[u, v] = index[v, u] = V + k; S[(fold == u) | (fold == v), V + k] = 0
    J = S.shape[1]; one_ = np.ones(m)
    X = [np.column_stack([one_, K3.cubic_basis(allW[:, :2])]), np.column_stack([one_, K3.cubic_basis(allW[:, :3])]),
         np.column_stack([one_, allW])]
    H = {}; rule = {}; carried = {}
    for t in (3, 2, 1):
        new = {}
        for pre in itertools.product((0, 1), repeat=t - 1):
            q = []
            for a in (0, 1):
                full = (*pre, a); rows = C[:, t - 1] & np.all(A[:, :t] == full, 1); r = np.flatnonzero(rows)
                B = (R.logistic(X[2][r], y[r], S[r]) if t == 3 else R.least_squares(X[t - 1][r], carried[full][r], S[r]))
                q.append(expit(X[2] @ B) if t == 3 else np.clip(X[t - 1] @ B, 0, 1))
            rule[pre] = q[1] > q[0]; new[pre] = np.where(rule[pre], q[1], q[0])
        carried = new
    d = np.zeros((3, m, J), bool); d[0] = rule[()]
    d[1] = np.where(d[0], rule[(1,)], rule[(0,)])
    d[2] = np.select([d[0] & d[1], d[0] & ~d[1], ~d[0] & d[1]], [rule[1, 1], rule[1, 0], rule[0, 1]], rule[0, 0])
    # value of each fold's rules
    g = GRID; truth = np.zeros(V)
    for v in range(V):
        a1, a2, a3 = (d[k][n:, v].astype(float) for k in range(3))
        p2 = K3.l2_prob(a1, g[:, 0], g[:, 1]); p3 = K3.l3_prob(a1, a2, g[:, 0], g[:, 2])
        pr = np.where(g[:, 2] == 1, p2, 1 - p2) * np.where(g[:, 3] == 1, p3, 1 - p3)
        truth[v] = np.sum(MASS * pr * K3.qbar0(a1, a2, a3, *g.T))
    d = d[:, :n]; X = [x[:n] for x in X]
    # mechanism
    cum = np.ones((n, J)); GG = []
    for t in range(3):
        rows = np.ones(n, bool) if t == 0 else C[:, t - 1]
        h = np.column_stack([np.ones(n), W[:, :2 + t], A[:, :t]])
        p = expit(h @ R.logistic(h[rows], A[rows, t], S[rows]))
        h = np.column_stack([h, A[:, t]])
        c = expit(h @ R.logistic(h[rows], C[rows, t].astype(float), S[rows]))
        cum = cum * np.where(A[:, t][:, None] == 1, p, 1 - p) * c; GG.append(np.clip(cum, .01, 1))

    def recursion(rl, tr):
        F, ok = [], np.ones((n, len(rl)), bool)
        for t in range(3):
            ok = ok & C[:, t][:, None] & ((A[:, t][:, None] == 1) == d[t][:, rl]); F.append(ok)
        St = S[:, tr]; Q = [None] * 3; c = C[:, 2]
        Q[2] = expit(X[2] @ R.logistic(X[2][c], y[c], (St * F[2])[c]))
        for t in (1, 0):
            c = C[:, t]; Q[t] = np.clip(X[t] @ R.least_squares(X[t][c], Q[t + 1][c], (St * F[t])[c]), 0, 1)
        return F, Q

    def curve(F, Q, r, col, g):
        out = Q[0][r, col]; nxt = [Q[1][r, col], Q[2][r, col], y[r]]
        for t in range(3):
            out = out + F[t][r, col] / GG[t][r, g] * (nxt[t] - Q[t][r, col])
        return out

    F, Q = recursion(np.arange(V), np.arange(V)); r = np.arange(n)
    base = curve(F, Q, r, fold, fold)
    pt = y; ic = 0.
    for t in (2, 1, 0):
        w = F[t][r, fold] / GG[t][r, fold]; o = logit(np.clip(Q[t][r, fold], 1e-5, 1 - 1e-5)); e = 0.
        for _ in range(50):
            p = expit(o + e); s = np.sum(w * (pt - p)) / np.sum(w * p * (1 - p)); e += s
            if abs(s) < 1e-12: break
        p = expit(o + e); ic = ic + w * (pt - p); pt = p
    psi = pt.mean(); ic = ic + pt - psi
    size = np.bincount(fold) / n
    out = {"psi": psi, "var": np.mean(ic**2) / n, "truth": float(size @ truth)}
    ov = [(v, u) for v in range(V) for u in range(V) if u != v]
    PF, PQ = recursion(np.arange(V, J), np.arange(V, J))
    KF, KQ = recursion(np.array([index[o] for o in ov]), np.array([o[0] for o in ov]))
    for name_, (FF, QQ) in {"exact": (PF, PQ), "exactg": (PF, PQ), "kept": (KF, KQ)}.items():
        T = np.zeros((V, V))
        for k, (v, u) in enumerate(ov):
            rr = np.flatnonzero(fold == v)
            T[v, u] = size[v] * np.mean(base[rr] - curve(FF, QQ, rr, k if name_ == "kept" else index[v, u] - V,
                                                           index[v, u] if name_ == "exactg" else v))
        out[name_] = np.sum(T * T.T); out[name_ + "_sq"] = np.sum(T * T)
    return out


if __name__ == "__main__":
    import run_copy
    name, secs, procs, off = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    t0, rows, i = time.time(), [], off
    with Pool(procs) as pool:
        while time.time() - t0 < secs:
            rows += pool.map(one, [(name, j) for j in range(i, i + 4 * procs)], chunksize=1); i += 4 * procs
    x = pd.DataFrame(rows); x.to_csv(f"{sys.argv[5]}/{name}_{off}.csv", index=False)
    print(json.dumps({k: (round(float(v), 4) if not isinstance(v, str) else v) for k, v in run_copy.summary(x, name).items()}))
