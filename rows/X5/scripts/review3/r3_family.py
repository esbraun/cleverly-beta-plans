"""Review 3: pass probability of the consistent robustness families of plan 5.3 and 5.4 at R = 2,000,
evaluated at the plan's own pilot means (rows/X5/scripts/plan/own*_*.txt) instead of at the
0.05 / 0.10 own-SD offsets the plan quotes.  Rows the plan did not pilot take the truth cell's pilot
(the plan's own reading: every consistent cell inherits the truth cell's finite-n offset).
P(equivalent) is `bias_equivalent_probability` (tests/studies/repeated_sizing.py)."""
import glob, os, re
import numpy as np
from scipy.stats import norm
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plan")
z, m = 2.5758, 0.25
pequ = lambda b, R=2000: norm.cdf(np.sqrt(R) * (m - abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + abs(b)) + z)
pil = {}
for f in sorted(glob.glob(os.path.join(HERE, "own*.txt"))):
    for line in open(f):
        if " R=" not in line:
            continue
        law, fam, cell = line.split()[:3]
        R = int(re.search(r"R=(\d+)", line).group(1))
        if R != (400 if fam == "static" else 300):  # the shared-draw pilots only
            continue
        pil[(law, fam, cell)] = [float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", line)]
cells = {
    ("S", "static"): "g1 g2 q1 q2 q3 h1 h2 r1 b1 b2 b3 p1 p2 g1+h1 g1+r1 q1+h1 q1+r1 h1+r1 h1+p1 r1+p1 b1+p1 b2+p2",
    ("S0", "static"): "g1 g2 h1 h2 b2 b3 b4 p1 p2 g1+h1 h1+p1 b2+p2 b4+p1",
    ("S", "ipsi"): "q1 q2 h1 h2 r1 b1 b2 b3 p1 p2 q1+h1 q1+r1 h1+r1 h1+p1 r1+p1 b1+p1 b2+p2",
    ("S0", "ipsi"): "h1 h2 b2 b3 b4 p1 p2 h1+p1 b2+p2 b4+p1",
}
for fam in ("static", "ipsi"):
    tot, nrow, npil, worst = 1.0, 0, 0, (0, None)
    for law in ("S", "S0"):
        for c in cells[(law, fam)].split():
            key = (law, fam, c)
            vals = pil.get(key)
            if vals is None:
                vals = pil[(law, fam, "truth")]
            else:
                npil += 1
            for v in vals:
                p = pequ(v); tot *= p; nrow += 1
                if abs(v) > abs(worst[0]):
                    worst = (v, key)
    print(f"{fam}: {nrow} rows, {npil} cells piloted, family P(equivalent) at the pilot means = {tot:.3f}; "
          f"largest |pilot| {worst[0]:+.3f} {worst[1]}")
for b in (0.10, 0.123, 0.13, 0.145, 0.156, 0.16, 0.183):
    print(f"  one row at b={b}: P(equivalent) R=2000 {pequ(b):.5f}  R=3000 {pequ(b, 3000):.5f}  R=4000 {pequ(b, 4000):.5f}")
# truth-cell offsets pooled over the two independent pilots (seed 1 shared draws, seed 2 fresh)
for name, a, ra, b_, rb in (("static iie", -0.108, 400, -0.069, 800), ("static ide", 0.045, 400, 0.091, 800),
                            ("ipsi ie[2]", -0.183, 300, -0.100, 600), ("ipsi de[2]", 0.119, 300, 0.111, 600),
                            ("ipsi ie[0.5]", -0.098, 300, -0.106, 600), ("ipsi de[0.5]", 0.109, 300, 0.065, 600)):
    pooled = (a * ra + b_ * rb) / (ra + rb); se = 1 / np.sqrt(ra + rb)
    print(f"  truth {name}: pooled {pooled:+.3f} (MC SE {se:.3f}); P(equivalent) per row at R=2000 {pequ(pooled):.5f}")
