"""M5: pass probabilities of the step-7 gates on two readings, from D-F18-2's held-out block (k=20, today's multiplier)."""
import json, math, sys
import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s
f = json.load(open(sys.argv[1]))["readings"]
Z99 = 2.5758
def sb_of(r): lo, hi = r["ratio_ci99"]; return (hi - lo) / (2 * Z99)
def p_point_cov(x, n, N, bar=0.935):
    # predictive P(point coverage >= bar) on N fits (Jeffreys beta-binomial)
    # normal approximation to the Jeffreys predictive: posterior var + sampling var on N
    a, b = x + 0.5, n - x + 0.5; mu = a / (a + b); v = mu * (1 - mu) / (a + b + 1) + mu * (1 - mu) / N
    return float(stats.norm.sf((bar - 0.5 / N - mu) / math.sqrt(v)))
def p_point_ratio(r, sb, n, N, bar=0.93):
    sf = sb * math.sqrt(n / N); return float(stats.norm.cdf((r - bar) / math.sqrt(sb**2 + sf**2)))
NEW = {"scale_L0.0065_noid": 2000, "scale_L0.0065_id": 2000, "scale_IS": 2000, "scale_rigidQ": 2000, "scale_noise30": 2000}
rows = []
def add(cell, est, N_total, ratio_gated, kind):
    r = f.get(f"{cell}:{est}")
    if r is None or not r["n"]: rows.append((cell, est, kind, None)); return
    n = r["n"]; x = r["coverage"] * n; N = N_total * n / 600.0; sb = sb_of(r)
    reg = s.p_coverage(x, n, N) * (s.p_ratio(r["ratio"], sb, n, N) if ratio_gated else 1.0)
    pt = p_point_cov(x, n, N) * (p_point_ratio(r["ratio"], sb, n, N) if ratio_gated else 1.0)
    rows.append((cell, est, kind, (r["coverage"], r["ratio"], n, round(N), reg, pt)))
    if kind == "new":
        print(f"   parts {cell}:{est} reg cov {s.p_coverage(x, n, N):.3f} reg ratio {s.p_ratio(r['ratio'], sb, n, N):.3f} pt cov {p_point_cov(x, n, N):.3f} pt ratio {p_point_ratio(r['ratio'], sb, n, N):.3f}")
for cell, N in NEW.items():
    for est in ("ey1", "ate"):
        add(cell, est, N, True, "new")
by = {c.name: c for c in s.CELLS}
for cell, est in s.CALIBRATION: add(cell, est, by[cell].R, True, "calibration")
for cell, est in s.COVERAGE: add(cell, est, by[cell].R, False, "coverage")
jr = jp = 1.0; jr_new = jp_new = 1.0
for cell, est, kind, v in rows:
    if v is None: print(f"{kind:11s} {cell}:{est} no supported held-out fits"); continue
    c, r, n, N, reg, pt = v
    print(f"{kind:11s} {cell:22s} {est:16s} cov {c:.3f} ratio {r:.3f} n {n} N {N:5d}  P(99% lower ends) {reg:.3f}  P(point >= 0.935 / 0.93) {pt:.3f}")
    jr *= reg; jp *= pt
    if kind == "new": jr_new *= reg; jp_new *= pt
print(f"joint new cells: lower-end reading {jr_new:.3f}, point reading {jp_new:.3f}")
print(f"joint all listed: lower-end reading {jr:.3f}, point reading {jp:.3f}")
