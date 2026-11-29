"""Rev 4 (M3, minor 4): read the fresh R = 1,000 pilots (own4_*.txt, seed 21, truth cell on the same
draws) and apply the rev-4 rules.  Consistent: flag a cell when the 99% interval of a pilot mean
(mean +- 2.5758 / sqrt(R), own SD) lies wholly outside +-0.123, or when its pilot minus the truth
cell's pilot does; family pass probability at the pilot point means at R = 1,000, 2,000, 3,000.
Must fail: P(discriminated) >= 0.999 at the one-sided 95% lower bound |mean| - 1.645 / sqrt(R).
Usage: consist4.py <own4 file> [<own4 file> ...]"""
import re, sys, numpy as np
from scipy.stats import norm
z, m = 2.5758, 0.25
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + abs(b)) + z)
pdisc = lambda g, R: norm.cdf(np.sqrt(R) * (abs(g) - m) - z)
for f in sys.argv[1:]:
    rows = {}
    for l in open(f):
        if " R=" not in l:
            continue
        law, fam, cell = l.split()[:3]; R = int(re.search(r"R=(\d+)", l).group(1))
        rows[cell] = (np.array([float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)]),
                      re.findall(r"\| (\S+): mean", l), l)
    se = 1 / np.sqrt(R); tr = rows.get("truth", (None,))[0]
    fam_p = {RR: 1.0 for RR in (1000, 2000, 3000)}; ncell = 0
    print(f"== {f}: {law} {fam}, R = {R}, MC SE {se:.3f}; truth cell " + " ".join(f"{x:+.3f}" for x in tr))
    for cell, (mo, keys, l) in rows.items():
        if cell == "truth":
            continue
        k = int(np.argmax(np.abs(mo)))
        flag = np.any(np.abs(mo) - z * se > 0.123); flag_d = np.any(np.abs(mo - tr) - z * se > 0.123)
        lb = abs(mo[k]) - 1.645 * se
        passes = re.search(r"passes p50 (\d+) p90 (\d+) p99 (\d+)", l); mx = re.search(r"max passes (\d+)", l)
        unc = re.search(r"at the cap of \d+ (\d+)", l) or re.search(r"unconverged (\d+)", l); nw = re.search(r"max Newton steps per tilt (\d+)", l)
        extra = (f" passes p50/p90/p99/max {'/'.join(passes.groups())}/{mx.group(1)} at cap (or >= 499 in older files) {unc.group(1)}" if passes else "") + (f" Newton max {nw.group(1)}" if nw else "")
        print(f"  {cell:9s} largest {keys[k]} {mo[k]:+.3f} (minus truth {mo[k]-tr[k]:+.3f}); "
              f"consistent-rule flag {bool(flag)} / minus-truth flag {bool(flag_d)}; "
              f"must-fail P(disc) at 95% lower bound {lb:.3f}: {pdisc(lb, 2000):.4f};{extra}")
        for RR in fam_p:
            fam_p[RR] *= np.prod([pequ(b, RR) for b in mo])
        ncell += 1
    print("  if every listed cell is consistent: family P at pilot means " + ", ".join(f"R={RR}: {p:.4f}" for RR, p in fam_p.items()) + f" ({ncell} cells)")
