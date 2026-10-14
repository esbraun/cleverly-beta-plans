"""X46 rev 2.1 (review2 MA1): the horizon-3 repeat-increment cell, from the S pilots at 8,000.

Statistic: median SE ratio minus draw-0 SE ratio on the same samples (SE ratio = mean SE / SD of
the estimate). Gate: 99% paired bootstrap upper endpoint below CEIL. Control: the median SE times
INFL (inflated_se_control). Pass and power at R replications from a normal approximation whose SE
is the pilot bootstrap SE scaled by sqrt(2000 / R); predictive pass integrates the pilot's error.
Usage: increment.py
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import norm
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x46/rem")
import pilot
HERE = "/home/claude/cleverly-beta-plans/_x46/rem"
CEIL, INFL, Z = 0.03, 1.05, norm.ppf(0.995)
d = pd.concat([pd.read_csv(f"{HERE}/{f}", float_precision="round_trip")
               for f in ("pilot3_g01_S_8000.csv.gz", "pilot3_g01b_S_8000.csv.gz")])
rng = np.random.default_rng(461)
for h in (2, 3):
    name = f"ate_regimen[always vs never @ t={h}]"
    p = d[d.name == name]; t = pilot.truth_of("S", name)
    e0, s0, em, sm = (p[c].to_numpy() for c in ("psi0", "se0", "psi_med", "se_med"))
    share = np.median(p.median_disp.to_numpy() / sm**2)
    def stat(i, k=1.0):
        return (k * sm[i]).mean() / em[i].std(ddof=1) - s0[i].mean() / e0[i].std(ddof=1)
    n = len(p); allr = np.arange(n)
    inc = stat(allr); ctl = stat(allr, INFL)
    boots = np.array([stat(rng.integers(0, n, n)) for _ in range(4000)])
    se = boots.std(ddof=1)
    num = sm.mean() / s0.mean() - 1; den = e0.std(ddof=1) / em.std(ddof=1) - 1
    print(f"h{h} samples {n} increment {inc:+.4f} bootstrap SE {se:.4f} control {ctl:+.4f}; "
          f"SE-numerator part {num:+.4f}, spread-denominator part {den:+.4f}; median displacement share {share:.4f}")
    for R in (4800, 6000):
        sR = se * np.sqrt(n / R)
        pas = norm.cdf((CEIL - Z * sR - inc) / sR)
        pred = norm.cdf((CEIL - Z * sR - inc) / np.sqrt(sR**2 + se**2))
        pow_ = 1 - norm.cdf((CEIL - Z * sR - ctl) / sR)
        print(f"   R {R}: SE {sR:.4f} pass {pas:.4f} predictive pass {pred:.4f} control power {pow_:.4f}; "
              f"pass at a true increment of 0.015 {norm.cdf((CEIL - Z*sR - 0.015)/sR):.4f}, of 0.02 {norm.cdf((CEIL - Z*sR - 0.02)/sR):.4f}")
