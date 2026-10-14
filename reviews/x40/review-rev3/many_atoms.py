"""Rev 3 R-b4 on list laws with many small atoms (40% of the mass), and a candidate aggregate rule.

Rules (A) and (C) as in atom_check.py.  Aggregate (candidate, not in rev 3): Pearson dispersion
X2 = sum_v (c(v) - lam(v))^2 / lam(v) over distinct values, z = (X2 - k) / sqrt(2 k); flag z > 6.
"""
import sys; sys.path.insert(0, "/home/claude/cleverly-beta-plans/reviews/x40/rev3")
import numpy as np
from scipy.stats import poisson
import atom_check as ac

def lam_of(c, W=10):
    k = len(c)
    pad = np.concatenate([np.zeros(W), c.astype(float), np.zeros(W)])
    have = np.concatenate([np.zeros(W), np.ones(k), np.zeros(W)])
    cs, hs = np.cumsum(np.r_[0, pad]), np.cumsum(np.r_[0, have])
    i = np.arange(k) + W
    return (cs[i + W + 1] - cs[i - W] - c) / np.maximum(hs[i + W + 1] - hs[i - W] - 1, 1)

def aggregate(a):
    v, c = np.unique(a, return_counts=True)
    lam = lam_of(c)
    k = len(c)
    x2 = np.sum((c - lam) ** 2 / lam)
    return (x2 - k) / np.sqrt(2 * k) > 6

def list_law(M, rnd):
    def law(n, r):
        a = ac.cont(n, r)
        on = r.random(n) < 0.40
        a[on] = np.linspace(3.0, 9.0, M)[r.integers(0, M, on.sum())]
        return np.round(a, 2) if rnd else a
    return law

laws = {
    "100 list points, 0.4% each, unrounded": list_law(100, False),
    "200 list points, 0.2% each, unrounded": list_law(200, False),
    "200 list points, 0.2% each, cent-rounded": list_law(200, True),
    "null: cent-rounded, no atom": lambda n, r: np.round(ac.cont(n, r), 2),
    "null: 0.015 grid, no atom": lambda n, r: np.round(ac.cont(n, r) / 0.015) * 0.015,
}
rng = np.random.default_rng(4008)
for name, law in laws.items():
    for n, reps in ((2_000, 200), (100_000, 20)):
        res = []
        for _ in range(reps):
            a = law(n, rng)
            fa, fc = ac.flags(a)
            res.append((fa > 0 or fc > 0, aggregate(a)))
        res = np.array(res)
        print(f"{name:42s} n={n:>7,}: rev 3 (A or C) {res[:, 0].mean():.3f}; aggregate {res[:, 1].mean():.3f} of {reps}")
