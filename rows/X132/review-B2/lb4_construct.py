"""Review B2 probe: is plan-B 5.1's LB4 constructible, and how strong is it?

Two nodes of LB0's form (L1 ~ N(0,1); A_t ~ Bern(expit(b0 + b1 L_t + 0.6 A_{t-1}));
L2 = 0.5 L1 + 0.7 A1 + N(0,1)), always regimen. Node 1 score correct. Node 2 score: the
follower (A1 = 1) mean of the true propensity within `cells` equal-probability cells of L2,
i.e. calibrated on its followers within every cell (per-node member mean exactly 0).
Population moments on a large sample; noncentrality of the cumulative member (ten groups of
Omega, weight M_{k-1}, null-form V) and of unit weights at n = 2000; chi-square power at
alpha = 0.05/20.
Usage: lb4_construct.py b1 cells [N]
"""
import sys

import numpy as np
from scipy.stats import chi2, ncx2


def expit(x):
    return 1 / (1 + np.exp(-x))


def main(b1: float, cells: int, N: int = 4_000_000, n: int = 2000) -> None:
    rng = np.random.default_rng(7)
    L1 = rng.normal(size=N)
    g1 = expit(-0.3 + b1 * L1)
    A1 = rng.random(N) < g1
    L2 = 0.5 * L1 + 0.7 * A1 + rng.normal(size=N)
    g2 = expit(-0.3 + b1 * L2 + 0.6 * A1)
    A2 = rng.random(N) < g2
    f = A1
    edges = np.quantile(L2[f], np.linspace(0, 1, cells + 1)[1:-1])
    cell = np.searchsorted(edges, L2)
    s2 = g2.copy()
    for c in range(cells):
        m = f & (cell == c)
        s2[m] = g2[m].mean()
    # pairs: step 1 all units, step 2 followers
    om = np.concatenate([1 / g1, (1 / (g1 * s2))[f]])
    w = np.concatenate([np.ones(N), (1 / g1)[f]])
    x = np.concatenate([A1 / g1 - 1, (A2 / s2 - 1)[f]])
    # expected residual (population) uses the true law: E[x | H] = w*(g/s - 1)
    ex = np.concatenate([np.zeros(N), (g2 / s2 - 1)[f]])
    v = np.concatenate([(1 - g1) / g1, ((1 - s2) / s2)[f]])
    q = np.quantile(om, np.linspace(0, 1, 11)[1:-1])
    g = np.searchsorted(q, om)
    for label, ww in (("shipped (M_{k-1})", w), ("unit weights", np.ones_like(w))):
        mg = np.bincount(g, ww * ex, 10) / N
        Vg = np.bincount(g, ww**2 * v, 10) / N
        lam = n * np.sum(mg**2 / Vg)
        crit = chi2.isf(0.05 / 20, 10)
        print(f"{label}: per-unit moments {np.round(mg, 4)}; n={n} noncentrality {lam:.1f};"
              f" power at 0.05/20 {ncx2.sf(crit, 10, lam):.3f}")
    node2 = np.array([(g2 / s2 - 1)[f & (cell == c)].mean() for c in range(cells)])
    print("per-node node-2 within-cell means (0 by construction):", np.round(node2, 6))
    print("node-2 score values:", np.round(np.unique(s2[f]), 3))
    print("99th pct of cumulative weight on followers:", round(float(np.quantile((1 / (g1 * s2))[f], 0.99)), 1))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(float(a[0]), int(a[1]), *(int(v) for v in a[2:]))
