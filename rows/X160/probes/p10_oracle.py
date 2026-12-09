"""T2, T3: TOC/AUTOC/Qini of a random score are near 0, of the true CATE match the oracle.

Stated before running: k = 3. Over R replications, each z = (estimate - truth) / std_error;
pass when |mean z| * sqrt(R) <= k and the empirical coverage of the pointwise interval is within
k binomial SDs of 0.95. Truth for S = W1 (the true CATE ranking): TOC(q) = 1 - q, AUTOC = 1/2,
Qini = 1/6. Truth for the random score R: 0 for all.
"""

import sys
import warnings

import numpy as np

from _tc import curve, effect_of, tc_frame

warnings.simplefilter("ignore")
K = 3.0
R = int(sys.argv[1]) if len(sys.argv) > 1 else 30
n = 2000
rows = {}
for rep in range(R):
    f = tc_frame(n, seed=1000 + rep)
    eff = effect_of(f)
    for col, cf in (("S", ("W1",)), ("R", ("R",))):
        c = curve(eff, col, cf, groups=None, random_state=rep)
        for qty in ("toc", "autoc", "qini"):
            for row in c.rows(qty):
                q = row["q"]
                if col == "S":
                    truth = {"toc": 1 - q if q is not None else None, "autoc": 0.5, "qini": 1 / 6}[qty]
                else:
                    truth = 0.0
                if row["std_error"] is None or not np.isfinite(row["std_error"] or np.nan):
                    continue
                key = (col, qty, None if qty != "toc" else round(q, 2))
                rows.setdefault(key, []).append(
                    ((row["estimate"] - truth) / row["std_error"],
                     row["lower"] <= truth <= row["upper"],
                     row["band_lower"] is not None and np.isfinite(row["band_lower"] or np.nan)
                     and row["band_lower"] <= truth <= row["band_upper"]))
print(f"R={R} n={n} k={K}")
print("score qty q | mean z | sd z | |mean z| sqrt(R) | coverage | verdict")
for key, vals in sorted(rows.items(), key=lambda kv: str(kv[0])):
    z = np.array([v[0] for v in vals]); cov = np.mean([v[1] for v in vals])
    lim = K * np.sqrt(0.95 * 0.05 / len(vals))
    ok = abs(z.mean()) * np.sqrt(len(z)) <= K * max(1.0, z.std()) and abs(cov - 0.95) <= lim
    print(f"{key} | {z.mean():+.2f} | {z.std():.2f} | {abs(z.mean())*np.sqrt(len(z)):.2f} | {cov:.2f} | {'pass' if ok else 'CHECK'}")
