"""Run from a cleverly-tmle checkout. 1st percentile of the deciding share, 4,000 draws, at the low counts; and at the entries' counts."""
import sys; sys.path.insert(0, ".")
import numpy as np, types
from tests.studies import few_cluster_point_laws as laws
from cleverly.longitudinal import _estimand_kinds as L
S = types.SimpleNamespace
print("law J  q01 of the W1 share | hits below .65, .75")
for law in ("equal10", "unequal_informative"):
    for J in (9, 10, 15, 20, 30, 39):
        C = []
        for r in range(4000):
            d = laws.draw(law, J, 9339000 + r); x = d.W1.to_numpy(); n = len(x); o = np.ones(n)
            C.append(L._cluster_shares(S(design=np.stack([o, x], 1)[:, None], weights=np.ones((n, 1))), S(weights=o, cluster=d.cluster.to_numpy()))[1])
        C = np.array(C); print(law, J, np.round(np.quantile(C, .01), 3), "|", (C < .65).mean(), (C < .75).mean(), flush=True)
