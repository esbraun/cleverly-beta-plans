"""Review B2 probe: an LB4 that separates. Node 2's true propensity also reads the lagged L1
(coefficient c); its score is the follower projection E[g2 | L2, A1 = 1] (50 fine cells of L2),
so the per-node member's mean is 0 in every group of the score while the error g2 - s2 moves
with L1, hence with M1 = 1/g1(L1). Same noncentrality read-out as lb4_construct.py.
Usage: lb4_lagged.py b1 c [n]
"""
import sys

import numpy as np
from scipy.stats import chi2, ncx2


def expit(x):
    return 1 / (1 + np.exp(-x))


def main(b1: float, c: float, n: int = 2000, N: int = 2_000_000, cells: int = 50) -> None:
    rng = np.random.default_rng(11)
    L1 = rng.normal(size=N)
    g1 = expit(-0.3 + b1 * L1)
    A1 = rng.random(N) < g1
    L2 = 0.5 * L1 + 0.7 * A1 + rng.normal(size=N)
    g2 = expit(-0.3 + b1 * L2 + c * L1 + 0.6 * A1)
    f = A1
    edges = np.quantile(L2[f], np.linspace(0, 1, cells + 1)[1:-1])
    cell = np.searchsorted(edges, L2)
    s2 = g2.copy()
    for k in range(cells):
        m = f & (cell == k)
        s2[m] = g2[m].mean()
    om = np.concatenate([1 / g1, (1 / (g1 * s2))[f]])
    w = np.concatenate([np.ones(N), (1 / g1)[f]])
    ex = np.concatenate([np.zeros(N), (g2 / s2 - 1)[f]])
    v = np.concatenate([(1 - g1) / g1, ((1 - s2) / s2)[f]])
    q = np.quantile(om, np.linspace(0, 1, 11)[1:-1])
    g = np.searchsorted(q, om)
    crit = chi2.isf(0.05 / 20, 10)
    for label, ww in (("shipped", w), ("unit weights", np.ones_like(w))):
        mg = np.bincount(g, ww * ex, 10) / N
        Vg = np.bincount(g, ww**2 * v, 10) / N
        lam = n * np.sum(mg**2 / Vg)
        print(f"b1={b1} c={c} {label}: n={n} noncentrality {lam:.1f}; power at 0.05/20 {ncx2.sf(crit, 10, lam):.3f}")
    sb = np.searchsorted(np.quantile(s2[f], np.linspace(0, 1, 11)[1:-1]), s2[f])
    node = np.bincount(sb, (g2 / s2 - 1)[f], 10) / f.sum()
    print("  per-node member moments in ten groups of s2 (should be ~0):", np.round(node, 5))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(float(a[0]), float(a[1]), *(int(v) for v in a[2:]))
