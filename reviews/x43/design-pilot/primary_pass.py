"""Predictive pass probability of the primary bias gate per rung (X43 families P and L).

Each primary row passes the S1 bias equivalence when the 99% t interval of its mean error lies
within 0.25 empirical SD; true bias ~ N(pilot bias, 1/k), study adds 1/R.
Usage: python primary_pass.py summary.csv [configs...]
"""
import math, sys
import pandas as pd
from scipy.stats import norm, t as student
R = 1000
half = float(student.ppf(0.995, R - 1)) / math.sqrt(R)
tab = pd.read_csv(sys.argv[1]); configs = sys.argv[2:]
tab = tab[tab.config.isin(configs)]
for n, g in tab.groupby("n"):
    joint, worst = 1.0, 1.0
    for _, r in g.iterrows():
        s = math.sqrt(1 / r.replicates + 1 / R); b = r.standardized_bias
        p = norm.cdf((0.25 - half - b) / s) - norm.cdf((-0.25 + half - b) / s)
        joint *= p; worst = min(worst, p)
    print(n, "rows", len(g), "joint", round(joint, 4), "worst row", round(worst, 4))
