"""Family pass probability of the IPSI consistent cells at their R = 1,000 pilot means, against R,
and the smallest multiple of 400 at or above 2,000 with a family pass of at least 0.95.
Usage: family4.py <own4 file> [...]   (the truth line and any listed must-fail cell are skipped)"""
import re, sys, numpy as np
from scipy.stats import norm
z, m = 2.5758, 0.25
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + abs(b)) + z)
skip = {"truth", "r1+b1"}
rows = []
for f in sys.argv[1:]:
    for l in open(f):
        if " R=" in l and l.split()[2] not in skip:
            rows.append((l.split()[0] + " " + l.split()[2], np.array([float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)])))
allb = np.concatenate([b for _, b in rows])
print(f"{len(rows)} cells, {allb.size} rows; largest |mean| {np.abs(allb).max():.3f}")
worst = sorted(((np.abs(b).max(), c) for c, b in rows), reverse=True)[:5]
print("largest cells:", ", ".join(f"{c} {v:.3f}" for v, c in worst))
for R in (2000, 2400, 2800, 3200, 3600, 4000, 4400, 4800, 5200, 6000):
    print(f"R={R}: family P {np.prod([pequ(b, R) for b in allb]):.4f}")
R = 2000
while np.prod([pequ(b, R) for b in allb]) < 0.95:
    R += 400
print("smallest R (multiple of 400, >= 2000) with family P >= 0.95:", R)
