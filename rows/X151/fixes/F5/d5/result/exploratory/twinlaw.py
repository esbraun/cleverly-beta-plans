"""Exploratory: the twin statistic of d5_select per law and estimand (not a rule; the declared test pools)."""
import sys
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X151/fixes/F5/d5")
import numpy as np, pandas as pd, glob
import d5cells as C, d5_select as S
U = "/home/user/cleverly-beta-plans/rows/X151/fixes/F5/d5/result/units/9daf50e223_a8e33bfe54"
F = 20
def load(cell):
    d = pd.concat([pd.read_csv(f, keep_default_na=False, na_values=[""]) for f in sorted(glob.glob(f"{U}/{cell}/*.csv.gz"))])
    d["err"] = d["err"].astype(object).fillna("").astype(str); d["ok"] = d["err"] == ""
    d["cov"] = d.ok & (d.lo_b0 <= d.truth) & (d.truth <= d.hi_b0)
    d = d.rename(columns={"est": "est"}); return d
for cell in C.TWIN_STRATUM:
    tw = cell[:-3] + "_noid"
    a, t = load(cell), load(tw)
    for e in sorted(a.est.unique()):
        s = a[(a.est == e) & a.ok & (a.c_lab >= F) & (a.c_fac < F)]
        tt = t[(t.est == e) & t.ok & (t.c_lab >= F)]
        if len(s) < 50: continue
        xs, ns, xt, nt, info = S.twin_keys(s, tt, F)
        if not len(ns): continue
        d, se, ub = S.twin_stat(xs, ns, xt, nt)
        print(f"{cell:14s} {e:4s} stratum {info['matched']:5d}/{info['stratum']:5d} cov {s['cov'].mean():.4f}  d {d:+.4f} se {se:.4f} z {d/se:+.2f}")
print()
for cell in ("L0.02_id","L0.03_id","ATT30_0.8_id","ATT30_0.7_id","mix6_id"):
    a = load(cell); s = a[(a.est == "ey1") & a.ok & (a.c_lab >= F)]
    lo = s[s.c_fac < F]
    print(f"{cell:13s} ey1 sup {len(s)} c_fac<F {len(lo)} const_cl share {lo.const_cl.mean():.3f} n_clusters med {s.n_clusters.median()} c_fac/c_lab med {(s.c_fac/s.c_lab).median():.3f}")
