"""Plan rev 8, 5.3: the static robustness cells' kinds under the weighted submodel.  Limits from
f8_*_static_w*.txt (population TMLE, 16 x 20 grid, bound 0.0147); own SD and pilot means from the
R = 400 seed-1 own-SD pilots own8_*.txt (POP_STATIC_TILT=weighted).  Prediction = limit / (own/eff).
Must fail when P(discriminated) at R = 2,000 is >= 0.999 at both the prediction and the pilot's
one-sided 95% lower bound |mean| - 1.645/sqrt(400) on some effect (5.1); otherwise a reading.
Usage: classify8.py"""
import glob, re
import numpy as np
from scipy.stats import norm
z, m, R = 2.5758, 0.25, 2000
pdisc = lambda b: norm.cdf(np.sqrt(R) * (abs(b) - m) - z)
def limits(files):
    out = {}
    for f in files:
        for l in open(f):
            if "|" in l and "static max tilt" in l:
                c = l.split()[0]; out[c] = [float(x) for x in l.split("|")[1].split("(")[0].split()]
    return out
def pilots(files):
    out = {}
    for f in files:
        for l in open(f):
            if " R=400" in l:
                c = l.split()[2]
                out[c] = [(float(a), float(b)) for a, b in re.findall(r"mean/ownSD ([+-][\d.]+) ownSD/effSD ([\d.]+)", l)]
    return out
eff_names = {"S": ("ide", "iie", "ite"), "S0": ("nde", "nie", "nte")}
cells = {"S": "g2+b1 g2+p1 q1+b1 h1+b2 r1+b2 g1+q3 h2+b3 q3+L1u g1+b1 q3+p1".split(),
         "S0": "g2+b4 g2+p1 h1+b2 h2+b3 g1+b4".split()}
for law in ("S", "S0"):
    L = limits(glob.glob(f"f8_{law}_static_w*.txt"))
    P = pilots(glob.glob(f"own8_{law}_static*.txt"))
    print(f"law {law}: cell | limit (eff SD) | prediction (own SD) | pilot mean (own SD) | kind")
    for c in cells[law]:
        lim, pil = L[c], P[c]
        pred = [l / oe if oe > 0.01 else float('nan') for l, (_, oe) in zip(lim, pil)]
        best = None
        for j in range(3):
            if c == "h1+b2" and j == 1:  # noqa
                continue  # iie's own SD collapses at fixed h and b limits (5.3); declared on ide
            b_ = abs(pil[j][0]) - 1.645 / 20
            pp, pb = pdisc(pred[j]), pdisc(b_)
            if pp >= 0.999 and pb >= 0.999 and (best is None or pb > best[2]):
                best = (eff_names[law][j], pp, pb)
        kind = f"must fail ({best[0]}; {best[1]:.4f}, {best[2]:.4f})" if best else "reading"
        f3 = lambda v: "(" + ", ".join("n/a" if (x != x or abs(x) > 100) else f"{x:+.2f}" for x in v) + ")"
        print(f"  {c:7s} | {f3(lim)} | {f3(pred)} | {f3([x for x, _ in pil])} | {kind}")
