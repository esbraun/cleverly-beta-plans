# Recompute P0-a..c and P0-e from p0-records.parquet at floors 5 and 10 (pilot.py's rules).
import json, sys, numpy as np, pandas as pd
from scipy.stats import beta
d=pd.read_parquet(sys.argv[1])
def ub(k,r): return 1.0 if k==r else beta.ppf(0.99,k+1,r-k)
def lb(k,r): return 0.0 if k==0 else beta.ppf(0.01,k,r-k+1)
def rate(x,unf):
    v=np.asarray(x,float); miss=~np.isfinite(v); h=(miss|(v==1)) if unf else (~miss&(v==1)); k=int(h.sum()); r=v.size
    return k/r, lb(k,r), ub(k,r), int(miss.sum())
below=lambda p,l: np.where(np.isfinite(p),(np.asarray(p)<l).astype(float),np.nan)
g=lambda n: d.loc[d.group==n]
for f in ("f5","f10"):
    print("floor",f)
    for c in ("0.8","1","1.2"):
        rows=g(f"fit-L1-{c}"); pop=json.loads(g(f"pop-L1-{c}").payload.iloc[0])
        slope=rows.slope.mean(); rule=rate(rows.slope_finding,True)
        share=np.mean(rows[f"low1_{f}"].to_numpy()==1.0)
        det=rate(below(rows[f"p1_{f}"],0.0125),False); det0=rate(below(rows[f"p0_{f}"],0.0125),False)
        anyf=rate(rows[f"iw_any_{f}"],False); unw=rate(rows.unweighted_any,False)
        print(f"  L1 c={c}: slope {slope:.3f} rule {rule[0]:.3f} | gap {pop.get('gap_'+f):.3f} lowest-largest share {share:.3f} | p1 member {det[0]:.3f} p0 member {det0[0]:.3f} any {anyf[0]:.3f} unweighted {unw[0]:.3f} groups {rows['groups1_'+f].mean():.1f}")
    for s in ("2","2.5","3"):
        rows=g(f"iw-LC-{s}")
        dr=rate(below(rows[f"p1_nocross_{f}"],0.05),False); cl=rate(below(rows[f"p1_{f}"],0.05),True); clm=rate(below(rows[f"p1_{f}"],0.0125),True)
        print(f"  LC sb={s}: dropped {dr[0]:.3f} (lb {dr[1]:.3f}) clustered@.05 {cl[0]:.4f} (ub {cl[2]:.4f}) member {clm[0]:.4f} notpsd {rows['notpsd1_'+f].mean():.4f}")
# oracle sizes by floor and law, plus group counts
for grp in ("iw-L0","iw-L1","iw-LW"):
    rows=g(grp)
    for f in ("f5","f10"):
        if f"p1_{f}" in rows and rows[f"p1_{f}"].notna().any():
            r1=rate(below(rows[f"p1_{f}"],0.0125),True); r05=rate(below(rows[f"p1_{f}"],0.05),True)
            print(f"{grp} {f}: member {r1[0]:.4f} (ub {r1[2]:.4f}) at .05 {r05[0]:.4f} groups {rows['groups1_'+f].mean():.1f} n mean {rows.n.mean() if 'n' in rows else 'na'}")
