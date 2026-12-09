"""T1, T4, T5: exact identities of the targeting curve (one fit, one pooled fluctuation).

With the grid at every j/n (n = 300), the AUTOC column lies in the span of the TOC columns, so
the same targeted fit gives AUTOC = (1/n) sum_j TOC(j/n) and Qini = (1/n) sum_j (j/n) TOC(j/n)
exactly (the rank weights H_n - H_{k-1} - 1 and (n+1-2k)/(2n)). Gain(q) = q (TOC(q) + ATE)
exactly at every grid point. Tolerance 1e-10.
"""

import warnings

import numpy as np

from _tc import curve, effect_of, tc_frame

warnings.simplefilter("ignore")
n = 300
f = tc_frame(n, seed=11)
eff = effect_of(f)
grid = [j / n for j in range(1, n + 1)]
c = curve(eff, "S", ("W1",), grid=grid, groups=None, n_half_samples=100)
toc = np.array([r["estimate"] for r in c.rows("toc")])
q = np.array([r["q"] for r in c.rows("toc")])
gain = np.array([r["estimate"] for r in c.rows("gain")])
rows_in_top = np.array([r["rows_in_top"] for r in c.rows("toc")])
print("grid points:", len(q), "rows_in_top == j:", bool(np.all(rows_in_top == np.arange(1, n + 1))))
print("T1 gain - q(TOC+ATE) max:", float(np.max(np.abs(gain - q * (toc + c.ate)))))
print("T1 AUTOC - mean TOC:", c.area("autoc")["estimate"] - toc.mean())
print("T1 Qini - mean q TOC:", c.area("qini")["estimate"] - np.mean(q * toc))
print("T7 TOC(1):", toc[-1], "interval:", c.rows("toc")[-1]["lower"])
print("span:", c.span)
# T4: ate equals the targeted fit's ATE? and TOC(q) + ATE = mean of targeted contrast in top q
print("T4 curve.ate:", c.ate, "fit ATE psi:", c.fit.estimates["ate"].psi if hasattr(c.fit, "estimates") else None)
# Substitution: with the targeted per-row contrast d, TOC(q) + ATE is the top-q mean of d.
d = (np.r_[toc[0] + c.ate, (gain[1:] - gain[:-1]) * n])  # per-rank targeted contrast from the gain
print("T5 per-rank contrast recovered from gain; first five:", np.round(d[:5], 4))
# Default grid: same identity Gain = q(TOC+ATE)
c2 = curve(eff, "S", ("W1",))
t2 = np.array([r["estimate"] for r in c2.rows("toc")]); q2 = np.array([r["q"] for r in c2.rows("toc")])
g2 = np.array([r["estimate"] for r in c2.rows("gain")])
print("default grid gain identity max:", float(np.max(np.abs(g2 - q2 * (t2 + c2.ate)))))
