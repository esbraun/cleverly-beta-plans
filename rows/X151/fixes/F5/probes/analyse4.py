"""Where the calibrated interval's remaining gap comes from: oracle-SE coverage (|psi-truth| <= 1.96 sd(psi)),
library-reference coverage with se_platt, and with a t reference at df = min(library df, arm Kish - 1)
(Kish of 1/g_n over the treated for ate/ey1, of 1/(1-g_n) over controls for ey0).
Usage: python analyse4.py OUT.csv [...]"""
import sys
import numpy as np, pandas as pd
from scipy.stats import t as tdist, norm
for path in sys.argv[1:]:
    d = pd.read_csv(path); d = d[d.variant == "lib"]
    for (spec, e), g in d.groupby(["spec", "est"], sort=False):
        sd = g.psi.std(); err = np.abs(g.psi - g.truth)
        q = (g.hi_ci - g.lo_ci) / (2 * g.se)
        k = g.kish_t if e in ("ate", "ey1") else g.kish_c
        dfk = np.minimum(g.df, k - 1); qk = tdist.ppf(0.975, dfk)
        z = (g.psi - g.truth) / g.se_platt
        print(f"{spec:20s} {e:4s} oracle {np.mean(err <= 1.96*sd):.3f}  lib {np.mean(err <= q*g.se):.3f}  platt {np.mean(err <= q*g.se_platt):.3f}"
              f"  platt+kishdf {np.mean(err <= qk*g.se_platt):.3f}  med df {g.df.median():5.1f}  skew(psi) {g.psi.skew():+.2f}  corr(err,se_pl) {np.corrcoef(g.psi-g.truth, g.se_platt)[0,1]:+.2f}")
