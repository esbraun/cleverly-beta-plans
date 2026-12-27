"""Share of draws that each check of the plan's rule takes off its floor, by the kind of covariate V.

python labelled.py    (run where hard.py is importable; needs cleverly installed)
"""
import types, numpy as np, hard
from cleverly.longitudinal import _estimand_kinds as L
S = types.SimpleNamespace
print("level   J  between-cluster  deciding share < .65 (V)  median share")
for J in (15, 30):
    for level in ("row", "icc0.5", "icc0.9", "icc0.99", "site", "t3", "in10", "in8", "in4"):
        b, s = [], []
        for r in range(500):
            d = hard.make(np.random.default_rng([339, r]), J, level); n = len(d); o = np.ones(n); v = d.V.to_numpy(float)
            D = S(weights=o, cluster=d.id.to_numpy()); m = S(design=np.stack([o, v], 1)[:, None], weights=np.ones((n, 1)))
            b.append(L._between_cluster_term(m.design, D)); s.append(L._cluster_shares(m, D)[1])
        s = np.array(s); print(f"{level:8s}{J:3d}  {np.mean(b):.3f}  {np.mean(s < .65):.3f}  {np.median(s):.2f}", flush=True)
