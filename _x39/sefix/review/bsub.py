import glob, json, math
import numpy as np
from scipy.stats import norm
S="/home/claude/cleverly-beta-plans/_x39/sefix/draws"
rows=[json.loads(x) for x in open(f"{S}/switch.jsonl")]; rows.sort(key=lambda r:r["replicate"])
def os_hi(x,q):
    xs=np.sort(x); k=int(math.ceil(q*(len(xs)+1))); return xs[min(max(k,1),len(xs))-1]
def os_lo(x,q):
    xs=np.sort(x); k=int(math.floor(q*(len(xs)+1))); return xs[min(max(k,1),len(xs))-1]
names=rows[0]["names"]; t=np.array(rows[0]["truth"])
res={B:{"bca":np.zeros((len(rows),3),bool),"supt":np.zeros(len(rows),bool),"crit":[], "w":np.zeros((len(rows),3))} for B in (99,199,399)}
for i,r in enumerate(rows):
    d=np.load(f"{S}/switch_draws_{r['replicate']}.npz"); bp=d["psi"].astype(float); bs=d["se"].astype(float)
    psi=np.array(r["psi"]); se=np.array(r["se"]); a=np.array(r["accel"])
    for B in (99,199,399):
        p=bp[:B]; s=bs[:B]
        for j in range(3):
            z0=norm.ppf(np.clip((p[:,j]<psi[j]).mean()+0.5*(p[:,j]==psi[j]).mean(),1/(B+1),B/(B+1)))
            lv=[norm.cdf(z0+(z0+zq)/(1-a[j]*(z0+zq))) for zq in (norm.ppf(0.025),norm.ppf(0.975))]
            lo,hi=os_lo(p[:,j],lv[0]),os_hi(p[:,j],lv[1])
            res[B]["bca"][i,j]=lo<=t[j]<=hi; res[B]["w"][i,j]=hi-lo
        c=os_hi(np.abs((p-psi)/s).max(1),0.95); res[B]["crit"].append(c)
        res[B]["supt"][i]=(np.abs(psi-t)<=c*se).all()
for B in (99,199,399):
    print(B, "bca cov", res[B]["bca"].mean(0).round(4), "mean width", res[B]["w"].mean(0).round(5), "supt", res[B]["supt"].mean().round(4), "crit mean/sd", np.mean(res[B]["crit"]).round(3), np.std(res[B]["crit"]).round(3))
# disagreement 199 vs 399
for j in range(3):
    a=res[199]["bca"][:,j]; b=res[399]["bca"][:,j]
    print(names[j], "199-only", int((a&~b).sum()), "399-only", int((~a&b).sum()))
