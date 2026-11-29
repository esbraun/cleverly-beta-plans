"""Sensitivity of the IPSI family's R to the engine pilot's reading of S h1+r1 ie[2], the one row
the b_u >= 0.25 rule reads on the plan's pilots.  The other 161 rows are taken as in family6.py
(own6_S_ipsi.txt, own6_S0_ipsi.txt, share 0.003); the row is set to |mean| = b and, when its
b_u = b + 2.5758/sqrt(1000) < 0.25, declared and read predictively, as plan 5.1 says.  Prints the
smallest R (multiple of 400, >= 2,000, up to 40,000) with family P >= 0.95, and the CPU-hours of
the IPSI study at that R (27 cells x R + 18 x 2,000 + 44,500 other equivalents, 2.5 s each).
Usage (from this folder): r6_threshold.py"""
import math, os, re, sys
import numpy as np
from scipy.stats import norm, binom
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan")
z, m, Rp, TAIL, SHARE = 2.5758, 0.25, 1000, 3.5, 0.003
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - np.abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + np.abs(b)) + z)
X, W = np.polynomial.hermite_e.hermegauss(60); W = W / W.sum()
pred = lambda b, R, sh: np.sum(W * pequ(np.abs(b + X / np.sqrt(Rp)) + sh, R))
def read(f):
    out = {}
    for l in open(os.path.join(HERE, f)):
        if " R=" in l and l.split()[2] not in ("truth", "r1+b1"):
            out[l.split()[2]] = [float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)]
    return out
cells = [(law, c, v) for law, f in (("S", "own6_S_ipsi.txt"), ("S0", "own6_S0_ipsi.txt")) for c, v in read(f).items()]
se = 1 / math.sqrt(Rp)
others = [b for law, c, v in cells for j, b in enumerate(v) if not (law == "S" and c == "h1+r1" and j == 4)]
assert len(others) == 161
def family(R, extra):
    k = math.ceil(SHARE * R); sh = k * TAIL / R
    p = 1.0
    for b in others + extra:
        p *= pred(b, R, sh) if abs(b) > 3 * se else pequ(abs(b) + sh, R)
    return p * binom.cdf(math.floor(0.01 * R + 1e-9), R, SHARE) ** len(cells)
for b in (0.185, 0.17, 0.168, 0.165, 0.16, 0.15, 0.14, 0.13):
    declared = b + z * se < 0.25
    R = next((R for R in range(2000, 40001, 400) if family(R, [b] if declared else []) >= 0.95), None)
    cost = None if R is None else (27 * R + 18 * 2000 + 44500) * 2.5 / 3600
    print(f"|mean| {b:.3f}: b_u {b + z * se:.3f}, {'declared' if declared else 'read'}; "
          f"smallest R {R}; IPSI study {cost and round(cost)} CPU-h")
