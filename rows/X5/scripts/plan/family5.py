"""IPSI consistent family sized with the pilot's Monte Carlo error and the harness's failure leg.

Rows: every effect of every IPSI consistent cell in the R = 1,000 seed-21 pilots
(own45_S_ipsi_cons.txt, own4_S0_ipsi.txt, with S0 p1 and h1+p1 from the engine-solver rerun
own5_S0_ipsi_p.txt).  A row is "collapsed" when its own SD is below COLLAPSE (0.5) of the
efficient SD: its standardized bias then reads a small bias in efficient SD as a large one, as for
h1+b2 (5.3).  The family pass at R is the product over the declared rows of
  - for a row more than 3 MC SE from zero: the predictive P(equivalent), the true bias integrated
    over N(mean, 1/R_p) (the review's r4_family.py reading);
  - for every other row: P(equivalent) at its mean;
each at |b| + k * TAIL / R, the harness's imputation leg with k = floor(0.01 R) refused fits put at
the surviving extreme (TAIL own SD from the mean) when the measured refused share is used instead
of the bound (SHARE, 0.003, the largest measured), k = ceil(SHARE R).
Usage: family5.py [<S file> <S0 file>]   (default: the score-solver own4/own45 files)"""
import math, re, numpy as np
from scipy.stats import norm
z, m, Rp, COLLAPSE, TAIL, SHARE = 2.5758, 0.25, 1000, 0.5, 3.5, 0.003
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - np.abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + np.abs(b)) + z)
X, W = np.polynomial.hermite_e.hermegauss(60); W = W / W.sum()
pred = lambda b, R, sh: np.sum(W * pequ(np.abs(b + X / np.sqrt(Rp)) + sh, R))
def read(f):
    out = {}
    for l in open(f):
        if " R=" in l:
            keys = re.findall(r"\| (\S+): mean", l)
            mo = [float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)]
            oe = [float(x) for x in re.findall(r"ownSD/effSD (\d+\.\d+)", l)]
            out[l.split()[2]] = list(zip(keys, mo, oe))
    return out
import sys
if len(sys.argv) > 2:
    S, S0 = read(sys.argv[1]), read(sys.argv[2])
else:
    S = read("own45_S_ipsi_cons.txt"); S0 = read("own4_S0_ipsi.txt")
    S0.update({k: v for k, v in read("own5_S0_ipsi_p.txt").items() if k != "truth"})
rows = [(law, c, k, b, oe) for law, d in (("S", S), ("S0", S0)) for c, v in d.items() if c not in ("truth", "r1+b1") for k, b, oe in v]
se = 1 / math.sqrt(Rp)
print(f"{len(rows)} rows")
col = [r for r in rows if r[4] < COLLAPSE]
print(f"collapsed rows (own/eff < {COLLAPSE}):")
for r in col:
    print(f"  {r[0]} {r[1]} {r[2]}: mean {r[3]:+.3f} own SD, own/eff {r[4]:.3f}, so {r[3]*r[4]:+.3f} efficient SD")
cells_col = sorted({(r[0], r[1]) for r in col})
print("cells with a collapsed row:", cells_col)
oth = [r for r in rows if (r[0], r[1]) in cells_col and r[4] >= COLLAPSE]
print("their other rows, largest |mean|:", max(abs(r[3]) for r in oth))
def fam(rs, R, share):
    k = math.ceil(share * R); sh = k * TAIL / R
    return np.prod([pred(r[3], R, sh) if abs(r[3]) > 3 * se else pequ(abs(r[3]) + sh, R) for r in rs])
decl = [r for r in rows if r[4] >= COLLAPSE]
print(f"declared rows: {len(decl)}; largest |mean| {max(abs(r[3]) for r in decl):.3f}; "
      f"rows > 3 MC SE: {[(r[0], r[1], r[2], r[3]) for r in decl if abs(r[3]) > 3 * se]}")
for R in (2000, 2400, 2800, 3200, 4000):
    print(f"R={R}: family P, all rows {fam(rows, R, SHARE):.3f}; collapsed rows read, not declared "
          f"{fam(decl, R, SHARE):.4f} (no failures {fam(decl, R, 0):.4f}; at the bound 0.01 {fam(decl, R, 0.01):.4f})")
