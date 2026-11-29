"""X81 plan review 3: per-cell readings of the 20 gate cells, and per_arm_replicates beside the
declared rule, with shifts. Run from cleverly-tmle: .venv/bin/python <this file>"""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from tests.studies import mtp_study_tools as t

d = pd.read_parquet("tests/canonical/adaptive_iptw/property-replicates.parquet")
d = d[d.cell.str.contains("known_arms|known_regimes") & (d.property == "interval_calibration")]
g = d.groupby("cell")
x = (g.std_error.mean() / g.estimate.std(ddof=1))
covd = g.covered.mean()
mse = g.std_error.std() / g.std_error.mean()
for c in x.index:
    print(f"{c:70s} se_ratio {x[c]:.4f} cover {covd[c]:.4f} cv(se) {mse[c]:.3f}")
xs = x.to_numpy()
for shift in (0.0, 0.0025, 0.005, -0.005):
    a = t.replicates_from_pilot((xs + shift).tolist(), 2000)
    b = t.per_arm_replicates((xs + shift).tolist(), 2000)
    print(f"shift {shift:+.4f}: replicates_from_pilot R={a['R']} tau={a['tau']:.4f}; "
          f"per_arm_replicates(20) R={b['R']} family={b['family_wise']:.4f} min cell {min(b['per_cell']):.4f}")
