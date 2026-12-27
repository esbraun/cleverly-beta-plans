"""Coverage of the intervals that carry no label today, by the share of clusters that decide V.

python byshare.py CSV LEVEL J    (CSV from hard.py; the draw is redrawn from its row order)
"""
import sys, types, numpy as np, pandas as pd, hard
from cleverly.longitudinal import _estimand_kinds as L
S = types.SimpleNamespace
path, level, J = sys.argv[1], sys.argv[2], int(sys.argv[3])
D = pd.read_csv(path); assert not (D.k == "lost").any()
k0 = D.k.iloc[0]; D["s"] = (D.k == k0).cumsum() - 1
share = []
for r in range(D.s.max() + 1):
    d = hard.make(np.random.default_rng([339, r]), J, level); n = len(d); o = np.ones(n)
    share.append(L._cluster_shares(S(design=np.stack([o, d.V.to_numpy(float)], 1)[:, None], weights=np.ones((n, 1))), S(weights=o, cluster=d.id.to_numpy()))[1])
D["share"] = np.array(share)[D.s]
D = D[D.st == "influence_curve"]; D["hit"] = (D.lo <= 0) & (D.hi >= 0)
for k, g in D.groupby("k"):
    b = pd.cut(g.share, [0, .5, .65, .75, 1.01])
    t = g.groupby(b, observed=True).hit.agg(["mean", "size"])
    print(path, k, "all %.3f (%d)" % (g.hit.mean(), len(g)), "; ".join(f"{i}: {m:.3f} se {np.sqrt(m*(1-m)/n):.3f} n={n:.0f}" for i, m, n in zip(t.index.astype(str), t["mean"], t["size"])), flush=True)
