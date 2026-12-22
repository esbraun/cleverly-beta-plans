"""X310: excess error variance of k2 over k10, split-noise free, from x310_read.py rows.csv.gz.

excess = (Var(err_k2) / E SE_k2^2) / (Var(err_k10) / E SE_k10^2) - 1, over fits that report an SE,
with a draw-level bootstrap; the shift on the same fits; and the R at which its 99% upper bound is
below 0.04 with probability 0.95 at a true excess of 0 and of 0.02 (one gate, no multiplicity).

Usage: python x310_excess.py ROWS.csv.gz [...]
"""

import sys, numpy as np, pandas as pd

rng = np.random.default_rng(2)
for p in sys.argv[1:]:
    d = pd.read_csv(p, low_memory=False)
    d = d[d.repeats == 1]
    for (c, name), s in d.groupby(["cell", "estimand"], sort=False):
        s = s.assign(e=s.psi - s.truth, v=s.se**2)
        a = {}
        for k in (2, 10):
            q = (
                s[s.K == k]
                .dropna(subset=["e", "v"])
                .groupby("draw")
                .agg(m=("e", "mean"), sq=("e", lambda x: (x**2).mean()), v=("v", "mean"))
            )
            a[k] = q
        ix = a[2].index.intersection(a[10].index)
        n = len(ix)
        w = np.vstack([np.ones(n) / n, rng.multinomial(n, np.ones(n) / n, 2000) / n])
        x = {
            k: (w @ a[k].loc[ix].sq.to_numpy() - (w @ a[k].loc[ix].m.to_numpy()) ** 2)
            / (w @ a[k].loc[ix].v.to_numpy())
            for k in a
        }
        g = x[2] / x[10] - 1
        se = g[1:].std()
        sh = (
            w
            @ (a[2].loc[ix].m - a[10].loc[ix].m).to_numpy()
            / np.sqrt(w @ a[10].loc[ix].v.to_numpy())
        )
        R = lambda t: int(np.ceil(n * (se * (2.326 + 1.645) / (0.04 - t)) ** 2))
        print(
            f"{c:8} {name[16:] if 'blip' in name else name:28} n={n} excess {g[0]:+.3f} se {se:.3f} ub99 {np.quantile(g[1:], 0.99):+.3f} | shift(SE reported) {sh[0]:+.3f} [{np.quantile(sh[1:], 0.005):+.3f},{np.quantile(sh[1:], 0.995):+.3f}] | R at 0: {R(0)}, at .02: {R(0.02)}"
        )
