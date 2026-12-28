"""Writes dose.csv: one line per run, estimand, strength and end of dose_drift.py and dose_bins.py.

`drift` is in standard errors, positive upward: a lower end above 0 or an upper end below 0 loses coverage."""
import glob, os, sys
import pandas as pd
out = []
for f in sorted(glob.glob(sys.argv[1] + "/dose-[0-9]*.csv") + glob.glob(sys.argv[1] + "/bins-*.csv")):
    t = pd.read_csv(f); t["z"] = t.drift / t["sd"]
    for (e, s, end), g in t.groupby(["estimand", "strength", "end"]):
        c = g.covered.astype(float)
        out.append(dict(run=os.path.basename(f)[:-4], n=t.n[0], estimand=e, strength=s, end=end, draws=g.seed.nunique(), drift=round(g.z.mean(), 3),
                        mc_error=round(g.z.sem(), 3), coverage=None if end == "point" else round(c.mean(), 4),
                        licensed=None if end == "point" else round(g.licensed.astype(float).mean(), 3)))
pd.DataFrame(out).to_csv(sys.argv[2], index=False)
