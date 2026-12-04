"""Size of the cumulative inverse-weight member on an oracle 3-node law (prototype, numpy only).

Law: L1 ~ N(0,1); A_t ~ Bern(expit(-0.3 + 1.2 L_t + 0.6 A_{t-1})); L_{t+1} = 0.5 L_t + 0.7 A_t + N(0,1).
Regimen: always treat. Oracle node scores. Member: sum over nodes of increments
M_{t-1}(D_t/s_t - 1) in ten groups of the cumulative score S_t (no floor merge in this prototype; every group is large at n = 2000),
null variance sum M_{t-1}^2 (1-s)/s; Wald on chi-square, and the independent-increment redraw.
"""
import sys
import numpy as np
from scipy.stats import chi2

def expit(x):
    return 1 / (1 + np.exp(-x))

def simulate(rng, n, T, b):
    L = rng.normal(size=n); Aprev = np.zeros(n)
    rows = []
    M = np.ones(n); S = np.ones(n); follow = np.ones(n, bool)
    for t in range(T):
        s = expit(-0.3 + b * L + 0.6 * Aprev)
        A = (rng.random(n) < s).astype(float)
        risk = follow.copy()
        rows.append((risk, s, A, M.copy(), S * s))
        follow = follow & (A == 1)
        M = np.where(follow, M / s, 0.0); S = S * s
        L = 0.5 * L + 0.7 * A + rng.normal(size=n); Aprev = A
    return rows

def groups(score, M, s, floor=10):
    edges = np.unique(np.quantile(score, np.linspace(0, 1, 11)[1:-1]))
    g = np.searchsorted(edges, score, side="left")
    return g

def stat(parts, draws=None, rng=None):
    score = np.concatenate([p[4][p[0]] for p in parts])
    g = groups(score, None, None)
    x_obs, v = [], []
    for risk, s, A, M, S in parts:
        ss, mm = s[risk], M[risk]
        x_obs.append(mm * (A[risk] / ss - 1)); v.append(mm**2 * (1 - ss) / ss)
    x_obs = np.concatenate(x_obs); v = np.concatenate(v)
    G = g.max() + 1
    m = np.bincount(g, x_obs, G); V = np.bincount(g, v, G)
    W = np.sum(m**2 / V)
    p_chi = chi2.sf(W, G)
    if draws:
        ss = np.concatenate([p[1][p[0]] for p in parts]); mm = np.concatenate([p[3][p[0]] for p in parts])
        Ws = np.empty(draws)
        for b in range(draws):
            Ad = (rng.random(ss.size) < ss)
            xd = mm * (Ad / ss - 1)
            md = np.bincount(g, xd, G); Ws[b] = np.sum(md**2 / V)
        p_rd = (1 + np.sum(Ws >= W)) / (draws + 1)
        return p_chi, p_rd
    return p_chi, np.nan

def main(reps=2000, n=2000, T=3, b=1.2, draws=399):
    rng = np.random.default_rng(20261204)
    ps = np.array([stat(simulate(rng, n, T, b), draws, rng) for _ in range(reps)])
    for a in (0.05, 0.0125):
        print(f"alpha {a}: chi-square {np.mean(ps[:,0] < a):.4f}  redraw {np.mean(ps[:,1] <= a):.4f}")

if __name__ == "__main__":
    main(*(int(x) if i < 2 or i == 2 else float(x) for i, x in enumerate(sys.argv[1:])))
