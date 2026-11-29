"""X81 plan review 3: how often the 5.1 pilot rerun (rule on x_j + d_j) returns no R.

d_j's sampling law is built from review2_paired.py's measured paired spread on 16 PD frames:
sd(psi5 - psi1) = 0.029 SE, sd(se5/se1) = 0.005, true shift ~ +0.0003. Within each of the 7
distinct cells d_j is shared (correlation > 0.98); across cells independent.
Run from cleverly-tmle: .venv/bin/python <this file>"""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from tests.studies import mtp_study_tools as t

rng = np.random.default_rng(3)
# 1. sampling SD of a paired SE-ratio difference at 400 frames
K, M = 400, 4000
p1 = rng.standard_normal((M, K)); p5 = p1 + 0.029 * rng.standard_normal((M, K))
s1 = 1 + 0.03 * rng.standard_normal((M, K)); s5 = s1 * (1 + 0.005 * rng.standard_normal((M, K)))
dd = s5.mean(1) / p5.std(1, ddof=1) - s1.mean(1) / p1.std(1, ddof=1)
print(f"paired d at 400 frames: mean {dd.mean():+.5f} sd {dd.std():.5f}")

d = pd.read_parquet("tests/canonical/adaptive_iptw/property-replicates.parquet")
d = d[d.cell.str.contains("known_arms|known_regimes") & (d.property == "interval_calibration")]
g = d.groupby("cell"); x = (g.std_error.mean() / g.estimate.std(ddof=1))
key = lambda c: {"ey_never": "ey0", "rr": "ate", "or": "ate"}.get(c.split("__")[0], c.split("__")[0])
lab = np.array([key(c) for c in x.index]); groups = sorted(set(lab))
print("groups", len(groups), {k: int((lab == k).sum()) for k in groups})
xs = x.to_numpy()
for sd_d, true in ((dd.std(), 0.0003), (0.003, 0.0003), (0.0015, 0.0)):
    Rs = []
    for _ in range(200):
        shared = dict(zip(groups, true + sd_d * rng.standard_normal(len(groups))))
        dj = np.array([shared[k] for k in lab]) + 0.0003 * rng.standard_normal(20)
        Rs.append(t.replicates_from_pilot((xs + dj).tolist(), 2000)["R"])
    none = sum(r is None for r in Rs); got = np.array([r for r in Rs if r is not None])
    print(f"d sd {sd_d:.4f} mean {true:+.4f}: P(no R) {none/200:.3f}; R quartiles "
          f"{np.percentile(got,[25,50,75]).astype(int).tolist() if got.size else None}; P(R>29200) {(got>29200).sum()/200:.3f}")
