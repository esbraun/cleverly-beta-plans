"""X310 sizing: the R and CPU cost at which ``excess`` passes G-v, by split allocation.

For each cell's worst estimand: the bootstrap SE of ``excess`` when a draw uses ``m10`` splits of
k10 and ``m2`` of k2 (both splits columns averaged over the pilot's splits in order), the R that
passes ``UB99 <= margin`` with probability 0.95 at a true excess of 0 and of half the margin, and
the CPU-hours of those fits.

    python x310_allocate.py ROWS.csv.gz [...]
"""

import sys

import numpy as np
import pandas as pd

Z = 2.326 + 1.645
MARGINS = (0.04, 0.06, 0.08)
rng = np.random.default_rng(3)
print(
    "| cell | k10, k2 splits | SE at 300 | CPU-s a draw | "
    + " | ".join(f"margin {m}: R (CPU-h) at 0; at half" for m in MARGINS)
    + " |"
)
print("| --- | --- | --- | --- |" + " --- |" * len(MARGINS))
for path in sys.argv[1:]:
    d = pd.read_csv(path, low_memory=False)
    d = d[(d.repeats == 1) & d.K.isin([2, 10])]
    sec = d.groupby("K").cpu_seconds.mean()
    for m10, m2 in ((1, 1), (1, 2), (1, 3), (1, 5), (2, 2), (2, 3), (2, 5)):
        worst = 0.0
        for _, s in d.groupby("estimand"):
            s = s.assign(e=s.psi - s.truth, v=s.se**2)
            t = {}
            for k, m in ((10, m10), (2, m2)):
                q = s[(s.K == k) & (s.split < m)].dropna(subset=["e", "v"])
                t[k] = (
                    q.groupby("draw")
                    .agg(m=("e", "mean"), v=("v", "mean"))
                    .join((q.e**2).groupby(q.draw).mean().rename("sq"))
                )
            ix = t[2].index.intersection(t[10].index)
            w = rng.multinomial(len(ix), np.full(len(ix), 1 / len(ix)), 2000) / len(ix)
            x = {
                k: (w @ a.loc[ix].sq.to_numpy() - (w @ a.loc[ix].m.to_numpy()) ** 2)
                / (w @ a.loc[ix].v.to_numpy())
                for k, a in t.items()
            }
            worst = max(worst, (x[2] / x[10]).std() * np.sqrt(len(ix) / 300))
        cost = m10 * sec[10] + m2 * sec[2]
        out = []
        for margin in MARGINS:
            r = [300 * (worst * Z / (margin * f)) ** 2 for f in (1.0, 0.5)]
            out.append("; ".join(f"{x:,.0f} ({x * cost / 3600:,.0f})" for x in r))
        print(
            f"| {d.cell.iloc[0]} | {m10}, {m2} | {worst:.3f} | {cost:.1f} | "
            + " | ".join(out)
            + " |"
        )
