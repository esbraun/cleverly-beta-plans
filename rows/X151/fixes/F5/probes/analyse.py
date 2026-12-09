"""Summarise f5_decomp.py output: per variant and estimand, the variance decomposition."""
import sys, json, numpy as np, pandas as pd
T = json.load(open("/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2/truths.json"))
for path in sys.argv[1:]:
    d = pd.read_csv(path)
    cell = d.cell.iloc[0]; law = cell.replace("iid_", "")
    print(f"\n== {cell}  R = {d.rep.nunique()}  (truths {law})")
    print("variant est  bias/sd   sd(psi)  SEratio  SEr_uncl  sd(L)/rootE(varL)  sd(L)/sd  sd(rem)/sd  corr(L,rem)  cover  "
          "E varR_lowtr/E varD0_lowtr  E varR_hictl/E varD0_hictl")
    for (v, e), g in d.groupby(["variant", "est"], sort=False):
        t = T[law][e]; s = g.psi.std(ddof=1); rem = g.psi - t - g.L
        cov = ((g.lo <= t) & (t <= g.hi)).mean()
        r1 = g.var_R_lowtr.mean() / g.varD0_lowtr.mean() if "var_R_lowtr" in g and g.varD0_lowtr.mean() > 0 and g.var_R_lowtr.notna().all() else np.nan
        r2 = g.var_R_hictl.mean() / g.varD0_hictl.mean() if "var_R_hictl" in g and g.varD0_hictl.mean() > 0 and g.var_R_hictl.notna().all() else np.nan
        print(f"{v:5s} {e:4s} {(g.psi.mean()-t)/s:+7.3f}  {s:.5f}  {np.sqrt((g.se**2).mean())/s:7.3f}  {np.sqrt(g.var_uncl.mean())/s:7.3f}"
              f"   {g.L.std()/np.sqrt(g.varL.mean()):7.3f}         {g.L.std()/s:7.3f}   {rem.std()/s:7.3f}   {np.corrcoef(g.L, rem)[0,1]:+7.3f}   {cov:.3f}"
              f"    {r1:7.3f}   {r2:7.3f}")
