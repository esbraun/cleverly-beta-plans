"""Rev 5: width multiplier of the hc3t correction on the controls and on all fits, by b.

EXPLORATORY: D3 phase A (viewed). Multiplier sqrt(1 + (2 + b)/vs) t(vs - 1) / z on each fit.
"""
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, ".")
from r5_common import Z, load  # noqa: E402

df = load()
df = df[np.isfinite(df.c_vs) & (df.se > 0)].reset_index(drop=True)
ctl = df.cell.isin(["ct_equal100", "iid_equal100"]).values
with open("out/r5_width.txt", "w") as out:
    print(__doc__, file=out)
    print(" b  ctl_med  ctl_p90  all_med  all_p90  vs200  vs50  vs25", file=out)
    for b in (0, 1, 2, 3, 4, 6, 8):
        k = np.sqrt(1 + (2 + b) / np.maximum(df.c_vs, 1)) * stats.t.ppf(0.975, np.maximum(df.c_vs - 1, 1)) / Z
        at = lambda v: np.sqrt(1 + (2 + b) / v) * stats.t.ppf(0.975, v - 1) / Z
        print(f"{b:2d}  {np.median(k[ctl]):.4f}  {np.quantile(k[ctl], .9):.4f}  {np.median(k):.4f}  "
              f"{np.quantile(k, .9):.4f}  {at(200):.4f}  {at(50):.4f}  {at(25):.4f}", file=out)
