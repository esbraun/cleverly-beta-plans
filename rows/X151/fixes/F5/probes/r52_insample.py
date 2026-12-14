"""Rev 5.2 (C2 of the confirmation of rev 5.1): the in-sample cells W, W0.16, A3 and A3_0.12 under
the leverage correction at b = 1-3, per support rung, promoted from the review's scratch
`insample.py`. It shows why these cells cannot feed the b selection: their worst cell-estimand
sits below 0.95 at every rung up to 240 (they are labelled below their own floor, 6b.3, C6).

  .venv/bin/python r52_insample.py > out/r52_insample.txt
"""
import os
import sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r5_common import Z, load
df = load(); df = df[np.isfinite(df.c_vs) & (df.se > 0) & df.cell.isin(["W", "W0.16", "A3", "A3_0.12"])]
def mult(c, b): return np.sqrt(1 + (2 + b) / np.maximum(c, 1.01)) * stats.t.ppf(0.975, np.maximum(c - 1, 1)) / Z
print(df.groupby(["cell", "est"]).c_vs.describe(percentiles=[.1, .5]).round(1)[["10%", "50%"]].to_string())
for b in (1, 2, 3):
    k = mult(df.c_vs, b)
    cv = (df.truth >= df.psi - (df.psi - df.lo) * k) & (df.truth <= df.psi + (df.hi - df.psi) * k)
    d = df.assign(cv=cv)
    for r in (15, 30, 60, 120, 240):
        s = d[d.c_vs >= r]
        per = s.groupby(["cell", "est"]).cv.agg(["mean", "size"])
        per = per[per["size"] >= 200]
        print(f"b={b} rung {r:3d}: n={len(s):6d} pooled {s.cv.mean():.3f}; worst cell-est "
              + (f"{per['mean'].idxmin()} {per['mean'].min():.3f} (n={int(per.loc[per['mean'].idxmin(), 'size'])})" if len(per) else "none"))
