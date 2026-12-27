"""Finding 1: coverage of the licensed limits alone.   python licensed_read.py FILE.csv

FILE is a file of plain_probe.py. `width` is the median standard error of an end over that of the fit
with the true nuisance functions. `added` is the mean shift of the end less that of the estimate, over
the standard error of the end in the second fit.
"""

import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], low_memory=False)
keys = ["draw", "estimand", "strength"]
true = d[d["learner"] == "true"].set_index(keys)
for (learner, e, s), g in d[d["learner"] != "true"].groupby(["learner", "estimand", "strength"]):
    g = g.set_index(keys)
    ref, bound = true.reindex(g.index), g["lower"].notna()
    keep = bound & (g["licensed"].astype(str) == "True")
    out = [f"{learner:7} {e} {s:9} refused {1 - bound.mean():.3f} licensed {keep.mean():.3f}"]
    for end in ("lower", "upper"):
        x, y = g[keep], ref[keep]
        c, n = x[f"cov_{end}"].astype(float).mean(), max(1, len(x))
        width = (x[f"se_{end}"] / y[f"se_{end}"]).median()
        added = ((x[end] - x["psi"] - y[end] + y["psi"]) / y[f"se_{end}"]).mean()
        error = np.sqrt(c * (1 - c) / n)
        out.append(f"{end} {c:.3f} ({error:.3f}) width {width:.2f} added {added:+.2f}")
    print(" | ".join(out), len(g[keep]))
