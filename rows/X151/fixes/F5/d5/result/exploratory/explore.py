"""Exploratory readings of the committed D5 units (no fit, no rule): rule 4' cells across b and F."""
import glob, sys
import numpy as np, pandas as pd
from scipy.stats import beta, t as st
U = "/home/user/cleverly-beta-plans/rows/X151/fixes/F5/d5/result/units/9daf50e223_a8e33bfe54"
def load(cell):
    d = pd.concat([pd.read_csv(f, keep_default_na=False, na_values=[""]) for f in sorted(glob.glob(f"{U}/{cell}/*.csv.gz"))])
    d["err"] = d["err"].astype(object).fillna("").astype(str)
    d["ok"] = d["err"] == ""
    return d
def cplo(x, n): return float(beta.ppf(0.005, x, n - x + 1)) if x > 0 else 0.0
cells = [("ATT30_0.8_id","ate"),("ATT30_0.8_id","ey1"),("L0.02_id","ate"),("L0.02_id","ey1"),("L0.02_noid","ate"),("L0.02_noid","ey1"),
         ("S0.01_4","ate"),("S0.01_4","ey1"),("SATT0.01_3","att"),("ATT6_0.9_noid","att"),("mix6_noid","att"),
         ("L0.01_id","ate"),("L0.01_id","ey1"),("L0.01_noid","ate"),("L0.01_noid","ey1")]
cache = {}
print("cell est | F=20 cov at b=0..4 (n sup) | F=25 b=0 | shipped at F=20")
for c, e in ([] if "--skip" in sys.argv else cells):
    d = cache.setdefault(c, load(c)); a = d[(d.est == e)]
    out = []
    for F in (20,):
        s = a[a.ok & (a.c_lab >= F)]
        for b in range(5):
            cov = ((s[f"lo_b{b}"] <= s.truth) & (s.truth <= s[f"hi_b{b}"])).to_numpy()
            out.append(f"{cov.mean():.4f}")
        n = len(s)
        shp = ((s.lo <= s.truth) & (s.truth <= s.hi)).mean()
    s25 = a[a.ok & (a.c_lab >= 25)]
    c25 = ((s25.lo_b0 <= s25.truth) & (s25.truth <= s25.hi_b0)).mean() if len(s25) else float("nan")
    print(f"{c:15s} {e:4s} | {' '.join(out)} (n {n}) | {c25:.4f} (n {len(s25)}) | {shp:.4f}")
# clustered near-floor: what a df on the cluster-sum count would do (approximate: limits rescaled about psi)
print("\nclustered fits, supported at F=20, c_fac < 20, b=0: coverage now, and with the t quantile at max(c_fac-1,1) in place of df_c (approx.)")
for c, e in [("L0.02_id","ey1"),("L0.02_id","ate"),("ATT30_0.8_id","ey1"),("ATT30_0.8_id","ate"),("L0.05_id","ey1"),("ATT30_0.7_id","ey1"),("L0.03_id","ey1")]:
    d = cache.setdefault(c, load(c)); a = d[(d.est == e) & d.ok & (d.c_lab >= 20)]
    s = a[a.c_fac < 20]
    q0 = st.ppf(0.975, s.df_c.astype(float)); q1 = st.ppf(0.975, np.maximum(s.c_fac.astype(float) - 1, 1))
    r = q1 / q0
    lo = s.psi - (s.psi - s.lo_b0) * r; hi = s.psi + (s.hi_b0 - s.psi) * r
    cov0 = ((s.lo_b0 <= s.truth) & (s.truth <= s.hi_b0)).mean()
    cov1 = ((lo <= s.truth) & (s.truth <= hi)).mean()
    tw = load(c.replace("_id", "_noid")) if c.replace("_id","_noid") not in cache else cache[c.replace("_id","_noid")]
    cache[c.replace("_id","_noid")] = tw
    t2 = tw[(tw.est == e) & tw.ok & (tw.c_lab >= 20)]
    tc = ((t2.lo_b0 <= t2.truth) & (t2.truth <= t2.hi_b0)).mean()
    print(f"{c:13s} {e:4s} n {len(s):5d} c_fac med {s.c_fac.median():5.1f} c_lab med {s.c_lab.median():5.1f} df_c med {s.df_c.median():5.1f}"
          f" cov {cov0:.4f} -> {cov1:.4f} (width x{np.median(r):.3f}); twin noid all supported {tc:.4f} (n {len(t2)})")
