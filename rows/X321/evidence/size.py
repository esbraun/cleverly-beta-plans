"""Pass probabilities of plan.md section 5, from the stored draws of the two existing studies.

Run from a cleverly-tmle checkout that holds both studies' files. Limits here are normal ones;
the study reads the shipped rule. Predictive: each cell's stored coverage under a uniform prior.
Left out: the reporting cells S8 to S10 and O2's cde_z1, which the study does not gate.
"""
import numpy as np
import pandas as pd
from scipy import stats

LEVELS = (0.85, 0.95, 0.975, 0.995)
rows = []
for study in ("ovb_limit_coverage", "learned_rule_ovb_limits"):
    d = pd.read_parquet(f"tests/canonical/{study}/property-replicates.parquet")
    d = d[(d.property == "interval_calibration") & (d.role == "positive")]
    if "withheld" in d:
        d = d[d.withheld == 0]
    for cell, g in d.groupby("cell"):
        if "cde_z1" in cell:
            continue
        side = -1 if "_lower__" in cell else 1
        gap = side * (g.estimate - g.truth) / g.std_error
        rows.append({"cell": cell, "n": len(g)} | {L: float((gap >= -stats.norm.ppf(L)).mean()) for L in LEVELS})
t = pd.DataFrame(rows)
print(len(t), "ends;", {L: (t[L].min(), t[L].max()) for L in LEVELS})


def predictive(share, n, R, test):
    k = np.arange(int(R * 0.75), R)
    ok = k[test(stats.beta.ppf(0.005, k, R - k + 1), stats.beta.ppf(0.995, k + 1, R - k))]
    q = stats.beta.ppf(np.linspace(0.005, 0.995, 100), share * n + 1, (1 - share) * n + 1)
    return float(np.mean(stats.binom.cdf(ok.max(), R, q) - stats.binom.cdf(ok.min() - 1, R, q)))


# gate: level read, times each end is read (two strengths, or one for a control), rule
GATES = {
    "default_level_coverage": (0.95, 2, lambda l, u: (l >= 0.92) & (u <= 0.98)),
    "upper_level_coverage": (0.975, 2, lambda l, u: l >= 0.955),
    "level_control": (0.85, 1, lambda l, u: u < 0.92),
    "wide_level_control": (0.995, 1, lambda l, u: l > 0.98),
}
for R in (16_000, 20_000, 24_000):
    out, joint = {}, 1.0
    for name, (L, times, test) in GATES.items():
        p = [predictive(c, n, R, test) for c, n in zip(t[L], t.n)]
        out[name] = (round(min(p), 4), round(float(np.prod(p)) ** times, 4))
        joint *= float(np.prod(p)) ** times
    print(R, out, "joint", round(joint, 4))
