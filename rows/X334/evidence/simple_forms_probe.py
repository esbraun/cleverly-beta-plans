"""The simple forms on refitted draws of a registered study: simple_forms_probe.py CONTRAST_CSV STUDY"""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from tests.studies.evidence import asymmetric_audit as audit, band_rerun
d = pd.read_csv(sys.argv[1]); G = {g.key: g for g in audit._load(band_rerun.record_for(sys.argv[2])).groups}
for k, x in d.groupby("group"):
    c = G[k].rows.reindex(x.replicate.to_numpy()); t = c.truth.to_numpy(float); sd = G[k].rows.estimate.std()
    r = (x.std_error / x.curve_se).to_numpy()
    low = x.estimate - (x.estimate - x.shipped_lower) / r; high = x.estimate + (x.shipped_upper - x.estimate) / r  # the interval with nothing added
    bare = ((low <= t) & (t <= high)).to_numpy(); full = ((x.shipped_lower <= t) & (t <= x.shipped_upper)).to_numpy()
    print(k, len(x), f"nothing added {bare.mean():.3f}, rule {full.mean():.3f}")
    for f in (1.05, 1.1, 1.2, 1.4):
        flag = r > f
        se = np.where(flag, x.std_error, x.curve_se).mean() / sd
        print(f"  F={f}: flagged {flag.mean():.3f}; nothing added covers {bare[~flag].mean():.3f} unflagged, {bare[flag].mean():.3f} flagged; SE/SD if only flagged fits are widened {se:.3f}")
