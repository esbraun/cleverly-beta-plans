"""Primary bias gate with a root-n trend per row: b(n) = c * sqrt(n0 / n), c fitted by least
squares over the rungs (each pilot bias has variance 1/k).  Pass probability at each candidate n
uses the fitted b(n) and its SE, plus the study's 1/R.
Usage: python primary_trend.py summary.csv n0 configs...
"""
import math, sys
import numpy as np, pandas as pd
from scipy.stats import norm, t as student
R = 1000
half = float(student.ppf(0.995, R - 1)) / math.sqrt(R)
tab = pd.read_csv(sys.argv[1]); n0 = int(sys.argv[2]); configs = sys.argv[3:]
tab = tab[tab.config.isin(configs)]
fits = {}
for (config, est), g in tab.groupby(["config", "estimand"]):
    x = np.sqrt(n0 / g.n.to_numpy()); y = g.standardized_bias.to_numpy(); k = g.replicates.to_numpy()
    c = float((x * y).sum() / (x * x).sum()); se = float(math.sqrt(1 / (k[0] * (x * x).sum())))
    resid = y - c * x
    fits[(config, est)] = (c, se, float((resid**2 * k).sum() / (len(y) - 1)))
for n in sorted(tab.n.unique()):
    joint = 1.0; worst = 1.0
    for (c, se, _) in fits.values():
        f = math.sqrt(n0 / n); b = c * f; s = math.sqrt((se * f) ** 2 + 1 / R)
        p = norm.cdf((0.25 - half - b) / s) - norm.cdf((-0.25 + half - b) / s)
        joint *= p; worst = min(worst, p)
    print(n, "joint", round(joint, 4), "worst", round(worst, 4))
print("fitted c at n0 (c, se, residual chi2/dof):")
for key, v in fits.items(): print("  ", key, tuple(round(z, 4) for z in v))
