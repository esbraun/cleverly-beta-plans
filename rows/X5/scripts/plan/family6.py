"""IPSI consistent family under the rule of plan 5.1: every row declared except a row whose 99%
upper bound b_u = |mean| + 2.5758/sqrt(R_p) reaches 0.25, which is read.  Per declared row,
P(equivalent) at R, read predictively (true bias ~ N(mean, 1/R_p)) for a row more than 3 MC SE
from zero and at its mean otherwise, each at |b| + k * 3.5 / R, the harness's imputation leg with
k = ceil(SHARE R) refused fits at the surviving extreme.  Per cell, the probability that its
refusals stay within the harness allowance floor(0.01 R), with refusals ~ Binomial(R, SHARE).
Usage: family6.py <S file> <S0 file> [SHARE]   (engine-solver pilots: own6_S_ipsi.txt own6_S0_ipsi.txt)"""
import math, re, sys, numpy as np
from scipy.stats import norm, binom
z, m, Rp, TAIL = 2.5758, 0.25, 1000, 3.5
SHARE = float(sys.argv[3]) if len(sys.argv) > 3 else 0.003
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - np.abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + np.abs(b)) + z)
X, W = np.polynomial.hermite_e.hermegauss(60); W = W / W.sum()
pred = lambda b, R, sh: np.sum(W * pequ(np.abs(b + X / np.sqrt(Rp)) + sh, R))
def read(f):
    out = {}
    for l in open(f):
        if " R=" in l and l.split()[2] not in ("truth", "r1+b1"):
            out[l.split()[2]] = [float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)]
    return out
cells = [(law, c, v) for law, f in (("S", sys.argv[1]), ("S0", sys.argv[2])) for c, v in read(f).items()]
se = 1 / math.sqrt(Rp)
read_rows = [(law, c, j, b) for law, c, v in cells for j, b in enumerate(v) if abs(b) + z * se >= 0.25]
print(f"{len(cells)} cells, {sum(len(v) for *_, v in cells)} rows; read by b_u >= 0.25: {read_rows}; refused share {SHARE}")
best = None
for R in range(2000, 8001, 400):
    k = math.ceil(SHARE * R); sh = k * TAIL / R
    rows = 1.0
    for law, c, v in cells:
        for b in v:
            if abs(b) + z * se >= 0.25:
                continue
            rows *= pred(b, R, sh) if abs(b) > 3 * se else pequ(abs(b) + sh, R)
    allow = binom.cdf(math.floor(0.01 * R + 1e-9), R, SHARE) ** len(cells)
    fam = rows * allow
    print(f"R={R}: rows {rows:.4f} x within-allowance {allow:.6f} = family P {fam:.4f}")
    if best is None and fam >= 0.95:
        best = R
print("smallest R (multiple of 400, >= 2000) with family P >= 0.95:", best)
