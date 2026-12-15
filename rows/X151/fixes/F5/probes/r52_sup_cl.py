"""Rev 5.2 (C1 of the confirmation of rev 5.1): the review's reading (i), promoted from its scratch
`sup_cl.py`. Coverage of supported clustered fits (c_lab >= 15) under the declared rev 5.1
multiplier, split by the cluster count vs_cl (c_fac), per cell-estimand and pooled by family
(ct, iid, sparse). Its stratum `sparse vs_cl [8,15)` is the C1 finding; `r52_c1.py` resolves it.

  .venv/bin/python r52_sup_cl.py > out/r52_sup_cl.txt

Run `r51_cl.py` first (it writes the ignored `out/r51_cl_ratio.csv.gz`).
"""
import os, sys
import numpy as np, pandas as pd
from scipy import stats
P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P)
from r5_common import ARM, PAIR, Z, load
df = load(); df = df[np.isfinite(df.c_vs) & (df.se > 0)]
r = pd.read_csv(os.path.join(P, "out", "r51_cl_ratio.csv.gz"))
df = df.merge(r, on=["cell", "rep"], how="left", suffixes=("", "_r"))
for a in ("a0", "a1", "att"):
    df[f"vscl_{a}"] = df[f"vs_{a}"] * df[f"t_vscl_{a}"] / df[f"t_vs_{a}_r"]
c = np.full(len(df), np.nan)
for est, a in ARM.items():
    if f"vscl_{a}" in df:
        m = (df.est == est).values; c[m] = df.loc[m, f"vscl_{a}"]
for est, (a, b) in PAIR.items():
    if f"vscl_{a}" in df and f"vscl_{b}" in df:
        m = (df.est == est).values; c[m] = np.minimum(df.loc[m, f"vscl_{a}"], df.loc[m, f"vscl_{b}"])
df["c_cl"] = c
d0 = df[df.c_cl.notna() & (df.c_vs >= 15)]
def mult(cf, cd, b): return np.sqrt(1 + (2 + b) / np.maximum(cf, 1.01)) * stats.t.ppf(0.975, np.maximum(cd - 1, 1)) / Z
def cov(d, k): return ((d.truth >= d.psi - (d.psi - d.lo) * k) & (d.truth <= d.psi + (d.hi - d.psi) * k))
rows = []
for (cell, est), d in d0.groupby(["cell", "est"]):
    lo = d.c_cl < 15
    o = dict(cell=cell, est=est, n=len(d), sh_cl_lt15=lo.mean(), sh_lt8=(d.c_cl < 8).mean())
    for b in (0, 2):
        cv = cov(d, mult(d.c_cl, d.c_vs, b))
        o[f"d{b}_lt15"] = cv[lo].mean() if lo.sum() >= 30 else np.nan
        o[f"n_lt15"] = lo.sum()
        o[f"d{b}_ge15"] = cv[~lo].mean()
    rows.append(o)
pd.set_option("display.width", 250)
t = pd.DataFrame(rows).round(3)
print(t[t.n_lt15 >= 30].to_string(index=False))
# pooled by family
d0 = d0.assign(fam=np.where(d0.cell.str.startswith("ct_"), "ct", np.where(d0.cell.str.startswith("iid"), "iid", "sparse")))
for b in (0, 2):
    cv = cov(d0, mult(d0.c_cl, d0.c_vs, b))
    for fam, g in d0.assign(cv=cv).groupby("fam"):
        for lo_, hi_ in ((0, 8), (8, 15), (15, 30), (30, 1e9)):
            s = g[(g.c_cl >= lo_) & (g.c_cl < hi_)]
            if len(s) >= 100:
                print(f"b={b} {fam:6} vs_cl [{lo_},{hi_}) n={len(s):6d} cov={s.cv.mean():.3f}")
print("--- within c_lab band [15,30), sparse clustered cells (excl ct, iid)")
s = d0[(d0.fam == "sparse") & (d0.c_vs < 30)]
for b in (0, 2):
    cv = cov(s, mult(s.c_cl, s.c_vs, b))
    for nm, m in (("vs_cl<15", s.c_cl < 15), ("vs_cl>=15", s.c_cl >= 15)):
        print(f"b={b} {nm:10} n={m.sum():6d} cov={cv[m].mean():.3f}")
    # row-only rule for reference
    cvr = cov(s, mult(s.c_vs, s.c_vs, b))
    print(f"b={b} row-count factor, vs_cl<15: {cvr[s.c_cl<15].mean():.3f}")
print("--- stratum vs_cl<15 among supported sparse clustered fits: full form (factor and df on vs_cl)")
s = d0[(d0.fam == "sparse") & (d0.c_cl < 15)]
for b in (0, 2):
    print(f"b={b} declared {cov(s, mult(s.c_cl, s.c_vs, b)).mean():.3f}  full {cov(s, mult(s.c_cl, s.c_cl, b)).mean():.3f}  n={len(s)}")
print("per-cell supported pooled declared, for comparison (b=0/2):")
for (c_, e_), g in d0[d0.cell.isin(["L0.02_id","ATT30_0.7_id","ATT30_0.8_id","L0.01_id"])].groupby(["cell","est"]):
    print(c_, e_, round(cov(g, mult(g.c_cl, g.c_vs, 0)).mean(),3), round(cov(g, mult(g.c_cl, g.c_vs, 2)).mean(),3), len(g))
