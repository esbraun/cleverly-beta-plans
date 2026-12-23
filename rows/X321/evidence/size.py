"""Pass probabilities of plan.md section 5, from the stored draws of the two existing studies.

Run from a cleverly-tmle checkout that holds both studies' files. Limits here are normal ones;
the study reads the shipped rule. Predictive: each cell's stored coverage under a uniform prior.
"""
import numpy as np
import pandas as pd
from scipy import stats

Z = {0.95: stats.norm.ppf(0.95), 0.975: stats.norm.ppf(0.975)}
rows = []
for study in ("ovb_limit_coverage", "learned_rule_ovb_limits"):
    d = pd.read_parquet(f"tests/canonical/{study}/property-replicates.parquet")
    d = d[(d.property == "interval_calibration") & (d.role == "positive")]
    if "withheld" in d:
        d = d[d.withheld == 0]
    for cell, g in d.groupby("cell"):
        side = -1 if "_lower__" in cell else 1
        gap = side * (g.estimate - g.truth) / g.std_error
        rows.append({"cell": cell, "n": len(g), **{L: float((gap >= -z).mean()) for L, z in Z.items()}})
t = pd.DataFrame(rows)
print(t.round(4).to_string())


def accepted(R, test):
    k = np.arange(int(R * 0.88), R)
    low, high = stats.beta.ppf(0.005, k, R - k + 1), stats.beta.ppf(0.995, k + 1, R - k)
    ok = k[test(low, high)]
    return ok.min(), ok.max()


def predictive(share, n, R, test):
    first, last = accepted(R, test)
    q = stats.beta.ppf(np.linspace(0.005, 0.995, 100), share * n + 1, (1 - share) * n + 1)
    return float(np.mean(stats.binom.cdf(last, R, q) - stats.binom.cdf(first - 1, R, q)))


for R in (10_000, 16_000, 20_000):
    legs = {0.95: lambda l, u: (l >= 0.92) & (u <= 0.98), 0.975: lambda l, u: u >= 0.96}
    p = {L: [predictive(c, n, R, legs[L]) for c, n in zip(t[L], t.n)] for L in legs}
    print(R, {L: (round(min(v), 4), round(float(np.prod(v)) ** 2, 4)) for L, v in p.items()})
