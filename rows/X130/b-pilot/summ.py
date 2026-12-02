import json,numpy as np
from collections import defaultdict
from scipy.stats import beta
d=defaultdict(list)
for l in open("ladder_results.jsonl"): r=json.loads(l); d[r["pipeline"]].append(r)
def cp(x,n):
    lo=beta.ppf(.025,x,n-x+1) if x>0 else 0; hi=beta.ppf(.975,x+1,n-x) if x<n else 1; return lo,hi
tot=0
for k,v in d.items():
    rho=np.array([x["rho"] for x in v]); p=np.array([x["pvalue"] for x in v]); s=np.array([x["secs"] for x in v]); tot+=s.sum()
    up=int(((p<0.05)&(rho>1)).sum()); lo=int(((p<0.05)&(rho<1)).sum()); n=len(v)
    lr=np.log(rho)
    print(f"{k:6s} n={n} up={up} ({cp(up,n)[0]:.2f},{cp(up,n)[1]:.2f}) lo={lo} meanlog={lr.mean():.3f} sd={lr.std(ddof=1):.3f} medrho={np.median(rho):.3f} secs={s.mean():.1f} se={np.mean([x['se'] for x in v]):.4f} psi={np.mean([x['psi'] for x in v]):.3f}")
print("total CPU-min", tot/60)
