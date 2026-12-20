"""S3-1: the cluster-level factor count c_fac on the few-cluster laws (known g, no fit), and the
shift of the exact factor (c + 1)/(c - 1) over today's first-order 1 + 2/c at b = 0.

PYTHONPATH=src:. python cshift.py      -- 300 draws per (law, J); c_fac = min over arms of
(sum_g H_g)^2 / sum_g H_g^2, H_g = sum over cluster g's arm-a rows of (1/g_a)^2.
"""
import numpy as np, warnings
warnings.simplefilter("ignore")
from tests.studies import few_cluster_arm_means as am
print("law | J | median c_fac | P(c<2) | P(c<3) | SE shift, median | SE shift, 90th pct")
for law in ("equal10", "unequal_informative", "equal10_arms", "unequal_arms"):
    for J in (4, 6, 8, 10, 15, 20, 30):
        cs = []
        for r in range(300):
            f = am.draw(law, J, 7000 + r)
            c = np.inf
            for a, col in ((1, "g1"), (0, "g0")):
                m = f["A"].to_numpy() == a
                h2 = (1.0 / f[col].to_numpy()[m]) ** 2
                H = np.bincount(f["cluster"].to_numpy()[m].astype(int), weights=h2)
                H = H[H > 0]
                if len(H): c = min(c, H.sum() ** 2 / (H ** 2).sum())
            cs.append(c)
        cs = np.array(cs); ok = np.isfinite(cs) & (cs > 1.0)
        sh = np.sqrt(((cs[ok] + 1) / (cs[ok] - 1)) / (1 + 2 / cs[ok])) - 1
        print(f"{law} | {J} | {np.median(cs):.2f} | {np.mean(cs < 2):.2f} | {np.mean(cs < 3):.2f} | {np.median(sh):.3f} | {np.quantile(sh, 0.9):.3f}")
