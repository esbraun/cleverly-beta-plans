"""Summarise f5_kish.py output: coverage and SE ratio of the library interval against the arm Kish
(inverse-propensity weights of the arm the estimand's residual term reads) and the curve's Kish
(cluster sums), medians and 10th percentiles. Usage: python analyse5.py OUT.csv [...]"""
import sys
import numpy as np, pandas as pd
print(f"{'spec':18s} {'est':4s} {'R':>4s} {'SEr':>6s} {'cov':>6s}  {'arm_kish med/p10':>16s}  {'curve_kish_cl med/p10':>21s}  {'curve_kish_row med':>18s}  {'satt_df_cl':>10s}")
for path in sys.argv[1:]:
    d = pd.read_csv(path)
    for (spec, e), g in d.groupby(["spec", "est"], sort=False):
        sd = g.psi.std(); cov = ((g.lo_ci <= g.truth) & (g.truth <= g.hi_ci)).mean()
        print(f"{spec:18s} {e:4s} {len(g):4d} {np.sqrt((g.se**2).mean())/sd:6.3f} {cov:6.3f}  {g.arm_kish.median():7.1f}/{g.arm_kish.quantile(.1):7.1f}  "
              f"{g.curve_kish_cl.median():10.1f}/{g.curve_kish_cl.quantile(.1):9.1f}  {g.curve_kish_row.median():18.1f}  {g.satt_df_cl.median():10.1f}")
