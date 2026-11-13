"""Rev 5 (PR 2 scope): on the declared run's replicates (550f4ae, property-replicates.parquet),
how do the identity-normal intervals of differences and arm means perform on the fits the
constant-cell or out-of-range rule withholds?  Reads committed artifacts only.
Usage: python withheld_diffs.py <property-replicates.parquet>"""
import sys, numpy as np, pandas as pd
from scipy import stats
z = stats.norm.ppf(.975)
d = pd.read_parquet(sys.argv[1])
d = d[~d.cell.str.contains("__")]
print(f"{'cell':28s}{'R':>6s}{'withheld':>9s}{'trigger counts':>34s}{'id-normal cov at withheld':>27s}{'cov elsewhere':>15s}")
for cell, g in d.groupby("cell"):
    w = g.withheld.fillna("").astype(str)
    if (w != "").sum() == 0:
        continue
    e, s, t = g.estimate.to_numpy(float), g.std_error.to_numpy(float), g.truth.to_numpy(float)
    cov = np.abs(e - t) <= z * s
    held = (w != "").to_numpy()
    counts = w[w != ""].value_counts().to_dict()
    print(f"{cell:28s}{len(g):6d}{held.mean():9.4f}{str(counts):>34s}{f'{cov[held].mean():.3f} ({cov[held].sum()}/{held.sum()})':>27s}{cov[~held].mean():15.4f}")
