"""Set C against sets A/B: per label, draws whose estimate, std_error and ratio_error all match."""
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/cleverly-tmle")
f = pd.read_csv("/home/user/cleverly-tmle/tests/canonical/mtp_density_tails/pilot.csv.gz", low_memory=False)
k = ["label", "replicate", "reading"]
F = ["estimate", "std_error", "ratio_error"]
old = f[f.pilot_set == 0].set_index(k)[F]
new = f[f.pilot_set == 1].set_index(k)[F]
old = old.loc[new.index]
def same(a, b, tol):
    a, b = a.to_numpy(float), b.to_numpy(float)
    both_nan = np.isnan(a) & np.isnan(b)
    return both_nan | (np.abs(a - b) <= tol * np.maximum(1, np.abs(b)))
for tol in (0.0, 1e-9):
    eq = pd.DataFrame({c: same(old[c], new[c], tol) for c in F}, index=new.index).all(axis=1)
    draw = eq.groupby(level=["label", "replicate"]).all()
    print(f"tol {tol}")
    for label, s in draw.groupby(level="label"):
        moved = sorted(s[~s].index.get_level_values("replicate").tolist())
        print(f"  {label:28s} draws {s.size:5d} identical {int(s.sum()):5d} moved {len(moved):4d}", moved[:30] if len(moved) <= 30 else "")
