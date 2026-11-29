"""Review 4: the static consistent family at R = 2,000 (plan 5.3), plug-in at the R = 400 pilot means
(as r3_family.py reads them) and predictive over N(mean, 1/400).  Usage: r4_family_static.py"""
import glob, re, numpy as np
from scipy.stats import norm
z, m = 2.5758, 0.25
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - np.abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + np.abs(b)) + z)
X, Wt = np.polynomial.hermite_e.hermegauss(60); Wt = Wt / Wt.sum()
cells = {"S": "g1 g2 q1 q2 q3 h1 h2 r1 b1 b2 b3 p1 p2 g1+h1 g1+r1 q1+h1 q1+r1 h1+r1 h1+p1 r1+p1 b1+p1 b2+p2".split(),
         "S0": "g1 g2 h1 h2 b2 b3 b4 p1 p2 g1+h1 h1+p1 b2+p2 b4+p1".split()}
pil = {}
for f in sorted(glob.glob("../plan/own*.txt")):
    for l in open(f):
        if " R=400" in l and " static " in l:
            law, _, c = l.split()[:3]
            pil[(law, c)] = np.array([float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)])
rows = [(law, c, b) for law in cells for c in cells[law] for b in pil.get((law, c), pil[(law, "truth")])]
for R in (2000, 2400, 3200):
    plug = np.prod([pequ(b, R) for *_, b in rows])
    pred = np.prod([np.sum(Wt * pequ(b + X / 20, R)) for *_, b in rows])
    print(f"static R={R}: {len(rows)} rows, plug-in {plug:.3f}, predictive (R_p = 400) {pred:.3f}")
