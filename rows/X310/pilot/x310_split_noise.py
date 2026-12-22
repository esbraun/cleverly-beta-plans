"""X310: does the SE see split noise? From x310_read.py rows.csv.gz, on complete draws only.

Prints the relative SE ratio of k2 and k5 to k10, the ratios of error variance and of mean SE^2
(k2 / k10), and split variance in units of the k10 mean SE^2 (99% draw-level bootstrap).

Usage: python x310_split_noise.py ROWS.csv.gz [...]
"""

import sys, numpy as np, pandas as pd

rng = np.random.default_rng(1)
B = 2000
for path in sys.argv[1:]:
    d = pd.read_csv(path, low_memory=False)
    d = d[d.repeats == 1]
    for (cell, name), s in d.groupby(["cell", "estimand"], sort=False):
        s = s.assign(e=s.psi - s.truth, v=s.se**2)
        P = {}
        for k in (10, 5, 2):
            q = s[s.K == k]
            P[k] = (
                q.pivot(index="draw", columns="split", values="e"),
                q.pivot(index="draw", columns="split", values="v"),
            )
        ok = None
        for e, v in P.values():
            g = e.index[(e.notna() & v.notna()).all(axis=1)]
            ok = g if ok is None else ok.intersection(g)
        E_ = {k: P[k][0].loc[ok].to_numpy() for k in P}
        V = {k: P[k][1].loc[ok].to_numpy() for k in P}
        n = len(ok)
        w = rng.multinomial(n, np.ones(n) / n, size=B) / n
        w = np.vstack([np.ones(n) / n, w])
        tot = {}
        se2 = {}
        sp = {}
        for k in P:
            m1 = w @ E_[k].mean(1)
            tot[k] = w @ (E_[k] ** 2).mean(1) - m1**2
            se2[k] = w @ V[k].mean(1)
            sp[k] = w @ E_[k].var(1, ddof=1)

        def f(x):
            return f"{x[0]:.3f} [{np.quantile(x[1:], 0.005):.3f},{np.quantile(x[1:], 0.995):.3f}]"

        rel = lambda k: np.sqrt(tot[k] / se2[k] / (tot[10] / se2[10]))
        print(
            f"{cell:8} {name[:34]:34} n={n} rel2 {f(rel(2))} rel5 {f(rel(5))} | V2/V10 {f(tot[2] / tot[10])} SE2sq ratio {f(se2[2] / se2[10])} | split10 {sp[10][0] / se2[10][0]:.3f} split2 {sp[2][0] / se2[10][0]:.3f} between2/tot10 {(tot[2][0] - sp[2][0]) / tot[10][0]:.3f}"
        )
