"""Refit hazard-mtp interval_calibration keys (levels and gaussian_density, replicates 0-3) and
write their rows, under the tree on PYTHONPATH.  Usage: refit_joint.py <out.csv>"""
import sys
import cleverly
import pandas as pd
from tests.studies import hazard_mtp_properties as p

sets = [s for s in p.FIT_SETS if s[0] == "interval_calibration" and s[5] in ("levels", "gaussian_density")]
rows = []
for family, stream, configuration, n, replicates, label in sets:
    for r in range(4):
        rows += p.fit_set_rows((family, stream, configuration, r, n, replicates, label))
pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
print(cleverly.__file__, len(rows), sets)
