"""What the simplest forms of the hidden-variance rule cost, from draws that exist already.

    python simple_forms.py --output OUT

Flag a fit when the SE with the added part is more than F times the SE of the curve. From the
committed draws of correlated-contrast-interval: the share flagged, and the coverage of the interval
WITHOUT the added part over the fits that are not flagged, beside its coverage over all fits.
From OUT/scan (20 draws a group): the share of flagged fits in each registered study."""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd
F = (1.0, 1.02, 1.05, 1.1, 1.2, 1.4)
a = argparse.ArgumentParser(); a.add_argument("--output", type=Path, required=True); o = a.parse_args()
pd.set_option("display.width", 220)
d = pd.read_parquet("tests/canonical/correlated_contrast_interval/property-replicates.parquet")
d = d[d.withheld == 0]
out = []
for cell, x in d.groupby("cell"):
    ratio = x.std_error / np.sqrt(np.maximum(x.std_error**2 - x.added, 1e-300))
    x = x[x.interval_scale == "skew_t"]; ratio = ratio.loc[x.index]
    row = dict(cell=cell, all=x.none_covered.mean(), reported=x.covered.mean())
    for f in F:
        keep = ratio <= f * (1 + 1e-9)
        row[f"flag>{f}"] = 1 - keep.mean(); row[f"cover<={f}"] = x.none_covered[keep].mean()
    out.append(row)
t = pd.DataFrame(out).round(3); print(t.to_string(index=False)); t.to_csv(o.output / "simple-forms-study.csv", index=False)
out = []
for p in sorted((o.output / "scan").glob("*/contrast.csv*")):
    x = pd.read_csv(p); x = x[x.scale == "skew_t"]
    if x.empty: continue
    r = x.std_error / x.curve_se
    m = r.groupby(x.group).mean()
    out.append(dict(study=p.parent.name, groups=x.group.nunique(), draws=len(x), mean_factor=r.mean(), worst_group=m.max(), **{f"flag>{f}": (r > f * (1 + 1e-9)).mean() for f in F}))
t = pd.DataFrame(out).round(3); print(t.to_string(index=False)); t.to_csv(o.output / "simple-forms-registered.csv", index=False)
