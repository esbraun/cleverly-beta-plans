# Independent recompute of P0-a, b, c, e and the P0-d size rates from p0-records.parquet.
import json, sys, numpy as np, pandas as pd
from scipy.stats import beta
d = pd.read_parquet(sys.argv[1])
ub = lambda k, r: beta.ppf(0.99, k + 1, r - k) if k < r else 1.0
lb = lambda k, r: beta.ppf(0.01, k, r - k + 1) if k > 0 else 0.0
def rej(p, lv, missing_counts):
    p = np.asarray(p, float); fin = np.isfinite(p)
    k = int(((p < lv) & fin).sum() + (missing_counts * (~fin).sum()))
    return k, p.size, int((~fin).sum())
for c in ("0.8", "1", "1.2"):
    r = d[d.group == f"fit-L1-{c}"]; pop = json.loads(d[d.group == f"pop-L1-{c}"].payload.iloc[0])
    sf = np.asarray(r.slope_finding, float)
    k1, n1, m1 = rej(r.p1_f10, 0.0125, False); k0, _, m0 = rej(r.p0_f10, 0.0125, False)
    anyf = np.asarray(r.iw_any_f10, float)
    print(f"L1 {c}: R={len(r)} slope mean {r.slope.mean():.4f} rule {np.nansum(sf==1)}/{len(sf)} (nan {np.isnan(sf).sum()}) "
          f"gap10 {pop.get('gap_f10')} lowest-largest {np.mean(r.low1_f10.to_numpy()==1):.4f} "
          f"p1 {k1/n1:.4f} (lb {lb(k1,n1):.4f}, nan {m1}) p0 {k0/n1:.4f} any {np.nanmean(anyf):.4f} groups {r.groups1_f10.mean():.2f}")
for s in ("2", "2.5", "3"):
    r = d[d.group == f"iw-LC-{s}"]
    k, n, m = rej(r.p1_nocross_f10, 0.05, False); kc, _, mc = rej(r.p1_f10, 0.05, True); km, _, _ = rej(r.p1_f10, 0.0125, True)
    print(f"LC {s}: dropped {k/n:.4f} lb {lb(k,n):.4f} | clustered .05 {kc/n:.4f} ub {ub(kc,n):.4f} | .0125 {km/n:.4f} ub {ub(km,n):.4f} | nan {mc} notpsd {r.notpsd1_f10.mean()}")
for g in ("iw-L0", "iw-L1", "iw-LW"):
    r = d[d.group == g]
    for f in ("f5", "f10"):
        p = r[f"p1_{f}"]
        if p.notna().sum() == 0: continue
        k, n, m = rej(p, 0.0125, True); k5, _, _ = rej(p, 0.05, True)
        print(f"{g} {f}: R={n} nan={m} .0125 {k/n:.4f} ub {ub(k,n):.4f} | .05 {k5/n:.4f} | groups {r['groups1_'+f].mean():.2f} | n {sorted(r.n.unique())[:5]}")
# what is p0 column, p1 column (default floor?) 
r = d[d.group == "iw-L1"]; print("iw-L1 p1 vs p1_f10 equal:", np.allclose(r.p1, r.p1_f10, equal_nan=True), " p0 .0125:", np.mean(r.p0 < .0125))
r = d[d.group == "iw-L0"]; print("iw-L0 p0 arm .0125:", np.mean(r.p0 < .0125), "p0_f10", np.mean(r.p0_f10 < .0125) if r.p0_f10.notna().any() else None)
r = d[d.group == "fit-large"]; print("fit-large cols:", r[["law","n"]].drop_duplicates().to_string(), r.iloc[0][[c for c in r.columns if r[c].notna().iloc[0]]].index.tolist())
