"""Rev 3.5 M5: the calibration pilot extension rule, simulated.  A pilot of M draws reads the SE
ratio with SD 1/sqrt(2M).  Plug-in pass probability at R = 3,200:
P = Phi((1.07 - r) sqrt(2R) - 2.576) - Phi((0.93 - r) sqrt(2R) + 2.576).
Rule: extend by 400 while P < 0.90; stop at P >= 0.90 (clear), at a confirmed departure (the
pooled 99% interval r +- 2.576/sqrt(2M) excludes 1), or after 3 extensions (cap)."""
import numpy as np
from scipy import stats
R, rng = 3200, np.random.default_rng(35)
def P(r): return stats.norm.cdf((1.07 - r) * np.sqrt(2 * R) - 2.576) - stats.norm.cdf((0.93 - r) * np.sqrt(2 * R) + 2.576)
grid = np.linspace(0.95, 1.05, 2001); ok = grid[P(grid) >= 0.90]
print("P >= 0.90 for pilot ratio in [%.3f, %.3f]" % (ok.min(), ok.max()))
for rho in (1.0, 0.98, 0.96):
    ext = []; out = {"clear": 0, "departure": 0, "cap": 0}; S = 200000
    for _ in range(S):
        M, tot, e = 400, rng.normal(rho, 1 / np.sqrt(800)) * 400, 0
        while True:
            r = tot / M
            if P(r) >= 0.90: out["clear"] += 1; break
            if abs(r - 1) > 2.576 / np.sqrt(2 * M): out["departure"] += 1; break
            if e == 3: out["cap"] += 1; break
            tot += rng.normal(rho, 1 / np.sqrt(800)) * 400; M += 400; e += 1
        ext.append(e)
    ext = np.array(ext)
    print("rho %.2f: E[ext] %.2f P(>=1) %.3f P(>=2) %.3f P(=3) %.3f q95 %d" % (rho, ext.mean(), (ext >= 1).mean(), (ext >= 2).mean(), (ext == 3).mean(), np.quantile(ext, .95)),
          {k: round(v / S, 3) for k, v in out.items()})
