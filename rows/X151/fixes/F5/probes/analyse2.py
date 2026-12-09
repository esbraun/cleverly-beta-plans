"""Summarise f5_cand.py output per (k, lo, variant, estimand)."""
import sys, json, numpy as np, pandas as pd
from scipy import stats
T = json.load(open("/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2/truths.json"))["mix30"]
print("k  lo    variant est   R    sd(psi)  bias/sd  SEr_lib SEr_iso SEr_hc3  cov_lib cov_iso cov_hc3  kish_t(med) gbar_low_t")
for path in sys.argv[1:]:
    d = pd.read_csv(path)
    for (k, lo, v, e), g in d.groupby(["k", "lo", "variant", "est"], sort=False):
        t = T[e]; s = g.psi.std(ddof=1)
        q = np.where(np.isfinite(g.df), stats.t.ppf(0.975, np.maximum(g.df, 1)), stats.norm.ppf(0.975))
        cl = ((g.lo_ci <= t) & (t <= g.hi_ci)).mean()
        out = f"{k:2d} {lo:.3f} {v:5s}  {e:4s} {len(g):4d}  {s:.5f}  {(g.psi.mean()-t)/s:+.3f}   {np.sqrt((g.se**2).mean())/s:.3f}"
        if e != "att":
            ci = lambda se: (np.abs(g.psi - t) <= q * se).mean()
            out += f"   {np.sqrt((g.se_iso**2).mean())/s:.3f}   {np.sqrt((g.se_hc3**2).mean())/s:.3f}    {cl:.3f}   {ci(g.se_iso):.3f}   {ci(g.se_hc3):.3f}"
        else:
            out += f"   {'':5s}   {'':5s}    {cl:.3f}   {'':5s}   {'':5s}"
        out += f"    {g.kish_t.median():6.1f}     {g.gbar_low_t.mean():.4f}"
        print(out)
