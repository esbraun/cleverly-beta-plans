"""Finding 3: read a file of rule_scale_probe.py.   python rule_scale_read.py FILE.csv

The mean and Monte Carlo error of each column, and on the study's law the difference of the boosted
fit from the study's own learners, which is the shift that the page prints.
"""

import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], low_memory=False)
if "refused" in d:
    lost = d[d["refused"].notna()]
    print(lost.groupby(["strength", "end", "refused"])["draw"].nunique().to_string())
    d = d[d["refused"].isna()]
names = [c for c in ("published", "centre", "own_scale", "gap", "true_gap", "estimate") if c in d]


def line(label, x):
    cells = [f"{c} {x[c].mean():+.3f} ({x[c].std() / np.sqrt(len(x)):.3f})" for c in x]
    print(label, len(x), "  ".join(cells))


for (learner, strength, end), x in d.groupby(["learner", "strength", "end"]):
    line(f"{learner} {strength} {end}", x[names].assign(covered=x["covered"].astype(float)))
if d["learner"].nunique() == 2:
    wide = d.pivot(index=["draw", "strength", "end"], columns="learner").dropna()
    for (strength, end), x in wide.groupby(["strength", "end"]):
        shift = {
            c: x[(c, "boost")].astype(float) - x[(c, "declared")].astype(float)
            for c in [*names, "covered"]
        }
        added = x["raw_centre"] - x["raw_estimate"]
        shift["one scale, less the estimate"] = (added["boost"] - added["declared"]) / x[
            ("se", "declared")
        ]
        line(f"boost less declared {strength} {end}", pd.DataFrame(shift))
