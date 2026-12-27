"""Findings 1 and 4: read a file of plain_probe.py.   python plain_read.py FILE.csv

`published` is the added bias as the committed summary defines it: the shift of the end over the
standard error of the end, less the shift of the estimate over the standard error of the estimate.
`one scale` takes the two shifts apart first and divides once by the standard error of the end. The
reference is the fit with the true nuisance functions. A draw with no bound for a learner is left out.
"""

import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], low_memory=False)
keys = ["draw", "estimand", "strength"]
true = d[d["learner"] == "true"].set_index(keys)
for learner in [k for k in d["learner"].unique() if k != "true"]:
    x = d[d["learner"] == learner].set_index(keys).join(true.add_suffix("_0"))
    for (e, s), g in x.groupby(["estimand", "strength"]):
        own = g[g["lower"].notna() & g["lower_0"].notna()]
        shift = (own["psi"] - own["psi_0"]) / own["se_0"]
        parts = [f"{learner:9}{e:4}{s:9}{len(own):5}/{len(g):5} shift {shift.mean():+.3f}"]
        for end in ("lower", "upper"):
            old = (own[end] - own[f"{end}_0"]) / own[f"se_{end}_0"] - shift
            new = (own[end] - own[f"{end}_0"] - own["psi"] + own["psi_0"]) / own[f"se_{end}_0"]
            cover = own[f"cov_{end}"].astype(float)
            m, k = cover.mean(), np.sqrt(len(own))
            parts.append(
                f"{end}: published {old.mean():+.3f} ({old.std() / k:.3f}) one scale "
                f"{new.mean():+.3f} ({new.std() / k:.3f}) coverage {m:.3f} "
                f"({np.sqrt(m * (1 - m)) / k:.3f}) true {own[f'cov_{end}_0'].astype(float).mean():.3f}"
            )
        parts.append(f"licensed {own['licensed'].astype(float).mean():.2f}")
        ratio = own["se_0"] / own["se_lower_0"], own["se_0"] / own["se_upper_0"]
        parts.append(f"se ratio {ratio[0].mean():.3f} {ratio[1].mean():.3f}")
        print(" | ".join(parts))
