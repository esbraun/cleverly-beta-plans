"""Forecast the verdicts of a registered study under the row's rule, from its committed property rows (plan 5.3).

usage: PYTHONPATH=<checkout> python forecast.py SLUG BASEDIR HEADDIR

Per cell the probe gives the median ratio of the standard errors, head over base. The committed standard errors take that ratio
and the committed hits are read again at the interval's critical value, which is recovered from the rows (the largest covered and
the smallest uncovered |estimate - truth| / SE, at the split with the fewest errors). The critical value is kept, although the new
degrees of freedom can only raise it, so the forecast errs toward too short an interval. The study's own summary then gives the verdicts.
"""
import sys, importlib, warnings; warnings.simplefilter("ignore")
from pathlib import Path
import numpy as np, pandas as pd
from tests.studies.evidence.registry import registered

slug, base, head = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
record = {r.slug: r for r in registered()}[slug]
module = importlib.import_module(record.properties_module)
files = sorted(record.artifacts.glob("property-replicates*.parquet"))
rows = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
keys = ["property", "cell"]
old, new = (pd.read_parquet(d / f"{slug}-properties.parquet") for d in (base, head))
both = old.merge(new, on=[*keys, "replicate"], suffixes=("", "_head"))
ratios = (both["std_error_head"] / both["std_error"]).groupby([both[k] for k in keys]).median()


def critical(z, hit):
    order = np.argsort(z); z, hit = z[order], hit[order]
    errors = np.concatenate([[hit.sum()], hit.sum() - np.cumsum(hit) + np.cumsum(~hit)])
    k = int(np.argmin(errors))
    return (z[max(k - 1, 0)] + z[min(k, len(z) - 1)]) / 2, errors[k] / len(z)


moved = []
rows["covered"] = rows["covered"].astype(int)
for cell, group in rows.groupby(keys, sort=False):
    r = float(ratios.get(cell, np.nan))
    if not np.isfinite(r) or abs(r - 1) < 1e-9:
        continue
    z = (group["estimate"] - group["truth"]).abs().to_numpy() / group["std_error"].to_numpy()
    good = np.isfinite(z)
    q, wrong = critical(z[good], group["covered"].to_numpy(bool)[good])
    hit = np.where(good, z <= q * r, group["covered"].to_numpy(bool)).astype(int)
    moved.append((cell[1], r, q, wrong, group["covered"].mean(), hit.mean()))
    rows.loc[group.index, "covered"] = hit
    rows.loc[group.index, "std_error"] = group["std_error"] * r
after = module.summarize_properties(rows).set_index(keys)
before = pd.read_csv(record.artifacts / "properties.csv").set_index(keys)
table = pd.DataFrame(moved, columns=["cell", "ratio", "critical", "misread", "coverage", "forecast"]).set_index("cell")
print(slug, "cells", len(before), "moved", len(table), "red now", int((~before.passed.astype(bool)).sum()), "red after", int((~after.passed.astype(bool)).sum()))
for key in after.index:
    was, now = bool(before.passed.get(key, True)), bool(after.passed[key])
    if was != now:
        info = table[~table.index.duplicated()].loc[key[1]].round(4).to_dict() if key[1] in table.index else {}
        own = both[(both["property"] == key[0]) & (both["cell"] == key[1])]
        for tag in ("", "_head"):  # the bracket of the critical value in each build
            z = (own["estimate" + tag] - own["truth" + tag]).abs() / own["std_error" + tag]
            info["bracket" + tag] = (round(z[own["covered" + tag] == 1].max(), 3), round(z[own["covered" + tag] == 0].min(), 3))
        print("NEW RED" if was else "mended ", key, before.role.get(key), info)
