"""Review 4: the IPSI consistent family at R = 4,400, read with the pilot's Monte Carlo error.
For each row: plug-in P(equivalent) at the pilot mean (the plan's family4.py), the predictive
P(equivalent) integrating the true bias over N(mean, 1/R_p), and the 99% interval of the mean.
Also the family pass with each row read minus the truth cell on the same draws.
Usage: r4_family.py  (reads the R = 1,000 pilots in ../plan/)"""
import re, numpy as np
from scipy.stats import norm
z, m, Rp = 2.5758, 0.25, 1000
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - np.abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + np.abs(b)) + z)
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(60); GH_W = GH_W / GH_W.sum()
def pred(b, R):  # E over true bias ~ N(b, 1/Rp)
    return np.sum(GH_W * pequ(b + GH_X / np.sqrt(Rp), R))
def read(f):
    out = {}
    for l in open(f):
        if " R=" in l:
            out[l.split()[2]] = np.array([float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)])
    return out
S = read("../plan/own45_S_ipsi_cons.txt"); S0 = read("../plan/own4_S0_ipsi.txt")
S0.update({k: v for k, v in read("../plan/own5_S0_ipsi_p.txt").items() if k != "truth"})
rows = []
for law, d in (("S", S), ("S0", S0)):
    tr = d["truth"]
    for c, b in d.items():
        if c == "truth":
            continue
        for j, x in enumerate(b):
            rows.append((f"{law} {c} [{j}]", x, x - tr[j]))
print(f"{len(rows)} rows (expect 162)")
se = 1 / np.sqrt(Rp)
hi = [(r[0], abs(r[1]) + z * se) for r in rows if abs(r[1]) + z * se >= 0.25]
print("rows whose 99% upper |bias| reaches 0.25 (unflagged by the plan's rule):", [(n, round(u, 3)) for n, u in hi])
for R in (2000, 4400, 6000, 8000):
    plug = np.prod([pequ(r[1], R) for r in rows]); pr = np.prod([pred(r[1], R) for r in rows])
    mt = np.prod([pequ(r[2], R) for r in rows])
    print(f"R={R}: family P plug-in {plug:.3f}  predictive {pr:.3f}  plug-in minus-truth {mt:.3f}")
w = max(rows, key=lambda r: abs(r[1]))
print(f"worst row {w[0]} mean {w[1]:+.3f} minus truth {w[2]:+.3f}; 99% interval [{w[1]-z*se:+.3f}, {w[1]+z*se:+.3f}]")
for b in (0.185, 0.20, 0.217, 0.23, 0.25):
    print(f"  P(equiv) at R=4400 if true |b| = {b}: {pequ(b, 4400):.3f}")
# The flat-prior predictive above is pessimistic for rows whose pilot mean is noise around 0.
# Isolate the rows that are clearly nonzero (|mean| > 3 MC SE) and read only those predictively.
sig = [r for r in rows if abs(r[1]) > 3 * se]
print("rows with |mean| > 3 MC SE:", [(r[0], r[1]) for r in sig])
for R in (4400, 6000, 8000, 13200):
    rest = np.prod([pequ(r[1], R) for r in rows if r not in sig])
    p = rest * np.prod([pred(r[1], R) for r in sig])
    print(f"R={R}: plug-in for noise rows x predictive for the clear rows: {p:.3f}")
