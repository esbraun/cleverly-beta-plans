"""X151-F1 rev 3 sizing: per-reading pass probabilities of the G1 band test at R."""
import numpy as np, pickle
from scipy import stats
z = stats.norm.ppf(0.995)
def sd(r, R): return r * np.sqrt(0.55 / R)
def p_cal(r, R):   # 99% interval inside [0.93, 1.07]
    s = sd(r, R); return max(0.0, stats.norm.cdf((1.07 - z * s - r) / s) - stats.norm.cdf((0.93 + z * s - r) / s))
def p_cons(r, R):  # interval wholly above 1, lower end <= 1.07
    s = sd(r, R); return max(0.0, stats.norm.cdf((1.07 + z * s - r) / s) - stats.norm.cdf((1 + z * s - r) / s))
def p_either(r, R):
    s = sd(r, R); lo = max(0.93 + z * s, 0); # union of [0.93+zs, 1.07-zs] and [1+zs, 1.07+zs]
    a1, b1, a2, b2 = 0.93 + z * s, 1.07 - z * s, 1 + z * s, 1.07 + z * s
    if a2 <= b1: return stats.norm.cdf((b2 - r) / s) - stats.norm.cdf((a1 - r) / s)
    return p_cal(r, R) + p_cons(r, R)
def p_covfloor(p, n):  # CP99 lower >= 0.92
    xs = np.arange(n + 1); lo = stats.beta.ppf(0.005, np.maximum(xs, 1e-9), n - xs + 1); lo[0] = 0
    return float(stats.binom.pmf(xs[lo >= 0.92], n, p).sum())
for R in (3600, 4000, 8000):
    print(R, "sd(1)=%.4f" % sd(1, R), " ".join(f"r{r}: cal {p_cal(r,R):.3f} cons {p_cons(r,R):.3f} either {p_either(r,R):.4f}" for r in (1.0, 1.03, 1.035, 1.05, 1.06, 1.07)),
          "misread1.10 %.2f" % p_cons(1.10, R), " cov0.934 floor %.3f" % p_covfloor(0.934, R), " cov0.95 floor %.4f" % p_covfloor(0.95, R))
for k in (60, 70, 80): print(k, "family at 0.9993: %.3f" % 0.9993 ** k)
A = pickle.load(open("cand3.pkl", "rb"))
for cell, rows in A.items():
    if cell[0].startswith(("lnorm", "geom", "unif")):
        r = rows[("V3ac", "Ktest_css")]; sh = r["sup"]
        print(cell, "share %.2f" % sh, "R", int(400 * np.ceil(4000 / sh / 400)) if sh > 0 else None)
