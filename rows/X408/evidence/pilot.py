"""Pilot, exploratory. Coverage of combinations of the incidences GIVEN that every follower of `rule` failed by visit 2.
The saturated estimator in closed form (checked against the library in repro/closed.py): F_j(t) = sum_w P(w) mean(I | A = follower, w)."""
import sys, numpy as np
from math import log
Z = 1.959963984540054
FUN = {  # weights on (P1, P2, Q1, Q2) of rule; "ctl": minus the same on ctl
 "T2": (0, 1, 0, 1), "P2": (0, 1, 0, 0), "P2-Q2": (0, 1, 0, -1), "T2-T1": (-1, 1, -1, 1), "rmst3": (1, 1, 1, 1),
 "1,.99": (0, 1, 0, .99), "1,.9": (0, 1, 0, .9), "1,.75": (0, 1, 0, .75), "1,.5": (0, 1, 0, .5)}
def cell(g, n, h1, d, share, ctl=False):
    w = g.integers(0, 2, n); a = g.integers(0, 2, n); f = (a == w) != ctl if False else a == w
    t = np.full(n, 3); u = g.random(n); v = g.random(n)
    p1 = np.where(f, h1, .1); p2 = np.where(f, 1 - d, .2)
    t[u < p1] = 1; t[(u >= p1) & (v < p2)] = 2
    J = g.random(n) < share
    I = np.stack([(t <= 1) & J, (t <= 2) & J, (t <= 1) & ~J, (t <= 2) & ~J], 1).astype(float)
    return w, a, f, t, I
def curves(w, r, I):
    lev = np.zeros(4); eif = np.zeros_like(I); n = len(w)
    for s in (0, 1):
        k = r & (w == s); mu = I[k].mean(0); pi = k.sum() / (w == s).sum()
        lev += (w == s).mean() * mu; eif[k] += (I[k] - mu) / pi; eif[w == s] += mu
    return lev, eif - lev
def one(g, n, h1, d, share):
    w, a, f, t, I = cell(g, n, h1, d, share)
    if (t[f] == 3).any(): return None
    L, C = curves(w, f, I); Lc, Cc = curves(w, a == 0, I); out = {}
    # truths
    F1, F2 = h1, 1 - (1 - h1) * d
    tr = np.array([F1 * share, F2 * share, F1 * (1 - share), F2 * (1 - share)])
    # ctl arm: A=0 follows rule when w=0 -> mixes the two laws
    c1, c2 = .5 * h1 + .5 * .1, .5 * F2 + .5 * (1 - .9 * .8)
    trc = np.array([c1 * share, c2 * share, c1 * (1 - share), c2 * (1 - share)])
    for k, x in FUN.items():
        x = np.array(x, float)
        for tag, l, c, tt in ((k, L @ x, C @ x, tr @ x), ("d:" + k, (L - Lc) @ x, (C - Cc) @ x, (tr - trc) @ x)):
            se = np.sqrt((c ** 2).mean() / n); out[tag] = (abs(l - tt) <= Z * se + 1e-15, se)
    return out
if __name__ == "__main__":
    seed = int(sys.argv[1]); R = int(sys.argv[2])
    print(f"{'n':>5} {'h1':>4} {'share':>5} {'d*m':>4} P(full) " + " ".join(f"{k:>7}" for k in list(FUN) + ["d:" + k for k in ("T2", "rmst3", "1,.9", "T2-T1")]))
    for n in (100, 600, 2000):
        for h1 in (.2, .7):
            for share in (.5, .1):
                for dm in (1, 3):
                    m = n / 2 * (1 - h1); d = dm / m; g = np.random.default_rng([seed, n, int(10 * h1), int(10 * share), dm]); got = []; tried = 0
                    while len(got) < R and tried < 40 * R:
                        tried += 1; o = one(g, n, h1, d, share)
                        if o: got.append(o)
                    keys = list(FUN) + ["d:" + k for k in ("T2", "rmst3", "1,.9", "T2-T1")]
                    print(f"{n:5} {h1:4} {share:5} {dm:4} {len(got)/tried:7.3f} " + " ".join(f"{np.mean([o[k][0] for o in got]):7.3f}" for k in keys), flush=True)
