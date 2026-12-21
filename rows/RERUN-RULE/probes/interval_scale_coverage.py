"""R3 probe: coverage of committed level rows under a range-logit interval, from committed rows.

No refit. For each study directory listed in /tmp/x/dirs.txt (cleverly-tmle #1232's ledger at
its head), take the cleverly rows whose interval is symmetric (Wald), whose estimand is a level
(not a contrast) and whose estimate and truth lie in (0, 1), and recompute the range-logit
interval at the committed z.  Compare coverage per cell (R >= 200).  Contrasts (MOVER) are not
probed: MOVER is asymptotically equivalent to Wald, and their level components move as below.
Run from the cleverly-tmle checkout: python <this file> /tmp/x/dirs.txt
"""

import sys

import numpy as np
import pandas as pd
from scipy.special import expit, logit

LEVEL_EXCLUDE = r" vs |ate|rd\[|difference|contrast|blip"
rows = []
for d in [line.strip() for line in open(sys.argv[1]) if line.strip()]:
    try:
        r = pd.read_parquet(f"tests/canonical/{d}/replicates.parquet")
    except Exception:
        continue
    need = {"estimate", "std_error", "truth", "ci_lower", "ci_upper", "estimand"}
    if not need <= set(r.columns):
        continue
    if "implementation" in r:
        r = r[r.implementation.astype(str).str.contains("cleverly")]
    r = r.dropna(subset=list(need))
    sym = np.isclose(r.ci_upper - r.estimate, r.estimate - r.ci_lower, atol=1e-9)
    inside = r.estimate.between(0, 1, inclusive="neither") & r.truth.between(0, 1, inclusive="neither")
    lv = r[sym & inside & ~r.estimand.astype(str).str.contains(LEVEL_EXCLUDE, regex=True)]
    if lv.empty:
        continue
    z = ((lv.ci_upper - lv.estimate) / lv.std_error).median()
    p = lv.estimate
    s = lv.std_error / (p * (1 - p))
    lo, hi = expit(logit(p) - z * s), expit(logit(p) + z * s)
    cov = pd.DataFrame(
        {
            "old": (lv.ci_lower <= lv.truth) & (lv.truth <= lv.ci_upper),
            "new": (lo <= lv.truth) & (lv.truth <= hi),
        }
    ).join(lv[[c for c in ("scenario", "n", "estimand") if c in lv]])
    g = cov.groupby([c for c in ("scenario", "n", "estimand") if c in cov]).agg(
        old=("old", "mean"), new=("new", "mean"), R=("old", "size")
    )
    g = g[g.R >= 200]
    if g.empty:
        continue
    d_cov = g.new - g.old
    rows.append((d, len(g), g.old.min(), d_cov.min(), d_cov.max(), int((g.new < 0.93).sum()), int((g.old < 0.93).sum())))
cols = ["dir", "cells", "min_old_cov", "min_dcov", "max_dcov", "new<.93", "old<.93"]
print(pd.DataFrame(rows, columns=cols).to_string())
