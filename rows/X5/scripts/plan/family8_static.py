"""Plan rev 8.1 (q3+h1 and q3+r1 added, own8_S_static_c4.txt). Plan rev 8 (weighted per-block static tilts, own8_* pilots): the static consistent family: every row declared, and (for comparison) the b_u >= 0.25 rule of plan
5.1 applied at these pilots' R_p = 400, where it is too wide to apply; P(equivalent) at |mean| + k * 3.5 / R with k = ceil(0.003 R) refused fits imputed at the
surviving extreme; rows more than 3 MC SE (R_p = 400) from zero read predictively.
Usage: family6_static.py"""
import math, re, numpy as np
from scipy.stats import norm, binom
z, m, Rp = 2.5758, 0.25, 400
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - np.abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + np.abs(b)) + z)
X, W = np.polynomial.hermite_e.hermegauss(60); W = W / W.sum()
pred = lambda b, R, sh: np.sum(W * pequ(np.abs(b + X / np.sqrt(Rp)) + sh, R))
S_cons = "g1 g2 q1 q2 q3 h1 h2 r1 b1 b2 b3 p1 p2 g1+h1 g1+r1 q1+h1 q1+r1 q3+h1 q3+r1 h1+r1 h1+p1 r1+p1 b1+p1 b2+p2".split()
S0_cons = "g1 g2 h1 h2 b2 b3 b4 p1 p2 g1+h1 h1+p1 b2+p2 b4+p1".split()
rows = {}
for law, files, cons in (("S", ["own8_S_static_c1.txt", "own8_S_static_c2.txt", "own8_S_static_c3.txt", "own8_S_static_c4.txt"], S_cons), ("S0", ["own8_S0_static_c.txt"], S0_cons)):
    for f in files:
        for l in open(f):
            if " R=" in l and l.split()[2] in cons:
                for k, mo, oe in re.findall(r"\| (\S+): mean/ownSD ([+-]\d+\.\d+) ownSD/effSD (\d+\.\d+)", l):
                    rows[(law, l.split()[2], k)] = (float(mo), float(oe))
print(len(rows), "rows; b_u >= 0.25 at R_p = 400:", [(k, v[0]) for k, v in rows.items() if abs(v[0]) + 2.5758 / 20 >= 0.25])
se = 1 / math.sqrt(Rp); decl = [v[0] for v in rows.values() if abs(v[0]) + z * se < 0.25]
for label, decl in (("b_u rule at R_p = 400", decl), ("every row declared", [v[0] for v in rows.values()])):
  for R in (2000, 2400):
      sh = math.ceil(0.003 * R) * 3.5 / R
      p = np.prod([pred(b, R, sh) if abs(b) > 3 * se else pequ(abs(b) + sh, R) for b in decl])
      p0 = np.prod([pequ(b, R) for b in decl])
      p *= binom.cdf(math.floor(0.01 * R + 1e-9), R, 0.003) ** (len(S_cons) + len(S0_cons))  # each cell within its allowance
      print(f"{label}: R={R}: {len(decl)} declared rows, family P {p:.4f} (no failures {p0:.4f})")
