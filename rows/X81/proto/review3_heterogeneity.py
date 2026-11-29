"""X81 plan review 3: is the spread of the 7 distinct gate readings real heterogeneity or noise?
GLS heterogeneity test with the joint bootstrap covariance, and the per_arm rule on 7 cells.
Run from cleverly-tmle: .venv/bin/python <this file>"""
import sys
import numpy as np, pandas as pd
from scipy.stats import chi2
sys.path.insert(0, ".")
from tests.studies import mtp_study_tools as t

rng = np.random.default_rng(11)
d = pd.read_parquet("tests/canonical/adaptive_iptw/property-replicates.parquet")
d = d[d.cell.str.contains("known_arms|known_regimes") & (d.property == "interval_calibration")]
E = d.pivot(index="replicate", columns="cell", values="estimate")
S = d.pivot(index="replicate", columns="cell", values="std_error")
cells = list(E.columns); E, S = E.to_numpy(), S.to_numpy()
rat = lambda i: S[i].mean(0) / E[i].std(0, ddof=1)
x = rat(np.arange(2000))
B = np.array([rat(rng.integers(0, 2000, 2000)) for _ in range(3000)])
# targeted representatives of the 7 distinct cells
reps = ["ey0__known_arms", "ey1__known_arms", "ate__known_arms", "ate_d__known_regimes",
        "ate_s__known_regimes", "ey_d__known_regimes", "ey_s__known_regimes"]
idx = [cells.index(r + "__correctly_specified") for r in reps]
x7, C7 = x[idx], np.cov(B[:, idx], rowvar=False)
W = np.linalg.inv(C7); one = np.ones(7)
mu = one @ W @ x7 / (one @ W @ one); Q = (x7 - mu) @ W @ (x7 - mu)
print(f"GLS mean {mu:.4f}; heterogeneity Q {Q:.2f} on 6 df, p = {chi2.sf(Q, 6):.4f}")
for a, b in (("ey1__known_arms", "ey0__known_arms"), ("ate__known_arms", "ey_s__known_regimes"),
             ("ate_s__known_regimes", "ey_s__known_regimes")):
    i, j = cells.index(a + "__correctly_specified"), cells.index(b + "__correctly_specified")
    diff = B[:, i] - B[:, j]
    print(f"{a} - {b}: {x[i]-x[j]:+.4f}, bootstrap SE {diff.std():.4f}, z {(x[i]-x[j])/diff.std():.2f}")
r7 = t.per_arm_replicates(x7.tolist(), 2000)
print(f"per_arm_replicates over 7 distinct cells: R {r7['R']}, family {r7['family_wise']:.4f}, "
      f"min cell {min(r7['per_cell']):.4f}")
for P in (2000, 4000, 6000, 8000):
    r = t.per_arm_replicates(x7.tolist(), P)
    print(f"  same readings at a pilot of {P}: R {r['R']}, family {r['family_wise']:.4f}")
