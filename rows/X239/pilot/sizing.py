"""Joint pass probability of the calibration cells, resampling pilot replicates with their correlation.

Usage: python sizing.py R[,R...] PILOT.csv [PILOT.csv ...]. Arms use separate draws, so their probabilities multiply.
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import beta
S = 400
def ci(k, n): return beta.ppf(.005, k, n - k + 1), beta.ppf(.995, k + 1, n - k)
def arm(path, R, calibrated, rng):
    d = pd.read_csv(path); d["rep"] = d.groupby(["law", "name"]).cumcount(); ok = np.ones(S, bool)
    for _, g in d.groupby("law"):
        E, Se, C = (g.pivot(index="rep", columns="name", values=v).to_numpy(float) for v in ("err", "se", "cov"))
        E = E - E.mean(0)
        if calibrated:
            Se = Se * E.std(0, ddof=1) / Se.mean(0); C = (abs(E) <= 1.959964 * Se).astype(float)
        m4 = (E**4).mean(0) / (E**2).mean(0) ** 2
        for s in range(S):
            i = rng.integers(0, len(E), R); r = Se[i].mean(0) / E[i].std(0, ddof=1)
            h = 2.576 * r * np.sqrt((m4 - 1) / (4 * R)); lo, hi = ci(C[i].sum(0), R)
            ok[s] &= ((r - h >= .93) & (r + h <= 1.07) & (lo >= .92) & (hi <= .98)).all()
    return ok.mean()
for R in map(int, sys.argv[1].split(",")):
    for cal in (True, False):
        p = [arm(f, R, cal, np.random.default_rng(1)) for f in sys.argv[2:]]
        print(R, "calibrated" if cal else "pilot plug-in", "per arm", np.round(p, 4), "joint", round(float(np.prod(p)), 4))
