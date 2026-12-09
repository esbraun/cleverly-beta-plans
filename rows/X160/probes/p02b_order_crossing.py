"""R7 witness: candidate order alone moves a max-T adjusted p-value across 0.05.

Searches a few synthetic data sets for a row whose adjusted p is near 0.05, then refits the
same candidates in all 24 orders (in sample, so the estimates are order-free to 1e-15).
"""

import itertools

import numpy as np

from _common import exposures_frame, table, tmle
from cleverly import rank_exposures

base = ("X0", "X1", "X2", "X3")
for seed in range(40):
    frame = exposures_frame(n=800, m=4, seed=seed, effects=[0.2, 0.18, 0.16, 0.0])
    res = rank_exposures(frame, outcome="Y", candidates=base, covariates=("W1", "W2"),
                         estimator=tmle(cross_fit=False))
    t = table(res)
    near = t[(t.adj > 0.04) & (t.adj < 0.06)]
    if near.empty:
        continue
    adj = {perm: table(rank_exposures(frame, outcome="Y", candidates=perm,
                                      covariates=("W1", "W2"),
                                      estimator=tmle(cross_fit=False))).loc[list(base), "adj"]
           for perm in itertools.permutations(base)}
    for cand in near.index:
        vals = np.array([a[cand] for a in adj.values()])
        print(f"data seed {seed} candidate {cand}: raw p {t.loc[cand, 'p']:.4f}; "
              f"adjusted p over 24 orders min {vals.min():.4f} max {vals.max():.4f}; "
              f"below 0.05 in {int((vals < 0.05).sum())}/24 orders")
        if vals.min() < 0.05 <= vals.max():
            lo = min(adj, key=lambda k: adj[k][cand]); hi = max(adj, key=lambda k: adj[k][cand])
            print(f"  order {lo} -> {adj[lo][cand]:.4f}; order {hi} -> {adj[hi][cand]:.4f}")
            raise SystemExit(0)
print("no crossing found")
