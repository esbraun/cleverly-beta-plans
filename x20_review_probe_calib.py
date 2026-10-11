import glob
import os

import pandas as pd

for f in glob.glob("tests/canonical/*/properties.csv"):
    s = pd.read_csv(f)
    if "property" not in s:
        continue
    c = s[s.property == "interval_calibration"]
    for r in c.itertuples():
        n_rep = getattr(r, "replicates", getattr(r, "n_replicates", None))
        print(
            os.path.basename(os.path.dirname(f)),
            r.cell,
            n_rep,
            round(r.se_ratio, 3),
            round(r.se_ratio_ci_lower, 3),
            round(r.se_ratio_ci_upper, 3),
            round(r.coverage, 3),
            r.passed,
        )
