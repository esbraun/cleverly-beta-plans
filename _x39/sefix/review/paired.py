import glob, json, math, sys
import numpy as np
from scipy.stats import binomtest, norm
S="/home/claude/cleverly-beta-plans/_x39/sefix/draws"
def load(mode):
    rows=[]
    for f in sorted(glob.glob(f"{S}/{mode}*.jsonl")):
        rows+=[json.loads(x) for x in open(f)]
    rows.sort(key=lambda r:r["replicate"]); return rows
def cov(rows,m,j):
    t=rows[0]["truth"][j]
    return np.array([r["intervals"][m][j][0]<=t<=r["intervals"][m][j][1] for r in rows])
def mcnemar(a,b):
    x=int((a&~b).sum()); y=int((~a&b).sum())
    p=binomtest(x,x+y,0.5).pvalue if x+y else 1.0
    return x,y,p
for mode,focus in (("band",["ey_regimen[high]","ey_regimen[switch]","ate_regimen[respond vs low]","ey_regimen[mix]"]),("switch",["ey_regimen[switch]","ate_regimen[switch vs low]"])):
    rows=load(mode); names=rows[0]["names"]
    print("==",mode,len(rows))
    for nm in focus:
        j=names.index(nm)
        c={m:cov(rows,m,j) for m in ("wald","bca","boot_t","boot_t_sym","jackknife_t","percentile")}
        out=[f"{m} {c[m].mean():.4f}" for m in c]
        print(nm, " ".join(out))
        for a,b in (("bca","wald"),("bca","jackknife_t"),("boot_t","bca"),("bca","percentile"),("jackknife_t","wald")):
            x,y,p=mcnemar(c[a],c[b]); print(f"   {a} vs {b}: {a}-only {x}, {b}-only {y}, exact McNemar p {p:.3f}")
    # joint
    t=np.array(rows[0]["truth"])
    for m in ("band_supt","band_supt_bootse","band_gauss","band_rademacher"):
        iv=np.array([r["intervals"][m] for r in rows]); ok=((iv[:,:,0]<=t)&(t<=iv[:,:,1])).all(1)
        print(" joint",m,f"{ok.mean():.4f}")
