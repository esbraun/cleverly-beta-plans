"""X310: the G-v measure, excess^z_K = Var(z_K) / Var(z_10) - 1 with z = err / SE per fit.

Reads x310_read.py's rows.csv.gz (k10 s0, k5 s0, k2 s0-s4, the gated allocation). Prints the
estimate, the bootstrap SE of its log at the draws read, the paired k2 - k10 coverage difference,
and the R at which the worst estimand passes margin 0.04 with probability 0.95 at a true 0.02
(final-look level 0.008).

    python x310_zvar.py ROWS.csv.gz [...]
"""

import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
NEED = (np.log(1.04) - np.log(1.02)) / (2.409 + 1.645)
print("| cell, estimand | draws | excess^z k5 (SE) | excess^z k2 (SE) | cov k2 - k10 (SE) | SE/SD k10, k2 | R at 0.02 |")
print("| --- | --- | --- | --- | --- | --- | --- |")
for path in sys.argv[1:]:
    d = pd.read_csv(path, low_memory=False)
    d = d[(d.repeats == 1) & ((d.split == 0) | (d.K == 2))].dropna(subset=["psi", "se"])
    d = d.assign(z=(d.psi - d.truth) / d.se, e=d.psi - d.truth, c=(d.lo <= d.truth) & (d.truth <= d.hi))
    for (cell, name), s in d.groupby(["cell", "estimand"], sort=False):
        t = {k: q.groupby("draw").agg(m=("z", "mean"), sq=("z", lambda x: (x**2).mean()), c=("c", "mean"))
             for k, q in s.groupby("K")}
        ix = t[2].index.intersection(t[5].index).intersection(t[10].index)
        n = len(ix)
        w = np.vstack([np.full(n, 1 / n), rng.multinomial(n, np.full(n, 1 / n), 4000) / n])
        v = {k: w @ a.loc[ix].sq.to_numpy() - (w @ a.loc[ix].m.to_numpy()) ** 2 for k, a in t.items()}
        lr = {k: np.log(v[k] / v[10]) for k in (5, 2)}
        diff = (t[2].loc[ix].c - t[10].loc[ix].c).to_numpy(float)
        ratio = [s[s.K == k].se.mean() / s[s.K == k].e.std() for k in (10, 2)]
        out = [f"{np.expm1(lr[k][0]):+.3f} ({lr[k][1:].std():.3f})" for k in (5, 2)]
        need = n * (lr[2][1:].std() / NEED) ** 2
        print(f"| {cell} {name.replace('blip_projection', '')} | {n} | {out[0]} | {out[1]} | "
              f"{diff.mean():+.4f} ({diff.std() / n**0.5:.4f}) | {ratio[0]:.2f}, {ratio[1]:.2f} | {need:,.0f} |")
