"""Share of draws below each bound: the study's own W1, and the pilots' covariates. python cost.py (from a cleverly-tmle checkout)"""
import sys, types; sys.path.insert(0, ".")
import numpy as np, hard
from cleverly.longitudinal import _estimand_kinds as L
from tests.studies import few_cluster_point_laws as laws
S = types.SimpleNamespace
def share(x, c):
    n = len(x); o = np.ones(n)
    return L._cluster_shares(S(design=np.stack([o, x], 1)[:, None], weights=np.ones((n, 1))), S(weights=o, cluster=c))[1]
def line(name, J, s): s = np.array(s); print(f"{name:22s}{J:3d}", *(f"{b}: {np.mean(s < b):.3f}" for b in (.65, .75, .85)), flush=True)
for law in ("equal10", "unequal_informative"):
    for J in (9, 15, 20, 30, 39):
        s = []
        for r in range(1500):
            d = laws.draw(law, J, 9339000 + r); s.append(share(d.W1.to_numpy(), d.cluster.to_numpy()))
        line(law, J, s)
for level in ("row", "t3", "logn", "icc0.5"):
    for J in (15, 30):
        s = []
        for r in range(500):
            d = hard.make(np.random.default_rng([339, r]), J, level); s.append(share(d.V.to_numpy(float), d.id.to_numpy()))
        line(level, J, s)
