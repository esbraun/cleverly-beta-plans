"""Read h2_leverage.py's file. python h2_leverage_an.py <csv>"""
import sys
import numpy as np, pandas as pd
from scipy import stats
z = stats.norm.ppf(0.975); rng = np.random.default_rng(3)
d = pd.read_csv(sys.argv[1])
for nm, g in d.groupby("name"):
    err = (g.psi - g.truth).to_numpy(); se = g.se.to_numpy(); sea = se * g.se_adj_ratio.to_numpy()
    sd = err.std(ddof=1); R = len(g)
    q = stats.t.ppf(0.975, np.maximum(g.nu.to_numpy(), 5))
    def ratio(s):
        idx = rng.integers(0, R, size=(2000, R)); b = s[idx].mean(1) / err[idx].std(1, ddof=1)
        return s.mean() / sd, *np.quantile(b, [0.005, 0.995])
    print(nm, f"R={R}", "hand/fit SE median", round(float(np.median(g.se_hand / g.se)), 4),
          "max |psi-psi_hand|", float(np.max(np.abs(g.psi - g.psi_hand))))
    for lab, s in (("plug-in", se), ("leverage-adjusted", sea)):
        r, lo, hi = ratio(s)
        print(f"   {lab:18s} se_ratio={r:.4f} [{lo:.4f},{hi:.4f}] normal={np.mean(np.abs(err) <= z*s):.4f} moment_t={np.mean(np.abs(err) <= q*s):.4f}"
              f" t-misses below/above truth {np.mean(err < -q*s):.4f}/{np.mean(err > q*s):.4f}")
