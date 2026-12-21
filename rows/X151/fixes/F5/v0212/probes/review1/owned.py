import json, math, sys
from scipy import stats
sys.path.insert(0,"<scratch>/wt-f5v")
from tests.studies import sparse_arm_support as s
d=json.load(open("<scratch>/wt-read/rows/X151/fixes/F5/v0212/select.json"))
c=d["steps_1_2"]["candidates"]
Z=2.5758
def pt_cov_lower(p,N,bar):
    x=s.xstar(N,bar); return stats.binom.sf(x-1,N,p)
def plug(name,v):
    st,side,b=name.split("_"); b=float(b); N=v["R"]; sf=v["ratio_se"]*math.sqrt(v["n"]/N)
    if st=="ratio":
        gap = v["ratio"]-b if side=="lower" else b-v["ratio"]
        return stats.norm.cdf(gap/sf - Z)
    if st=="coverage":
        if side=="lower": return pt_cov_lower(v["coverage"],N,b)
        return pt_cov_lower(1-v["coverage"],N,1-b)
    return float('nan')
for k,cand in c.items():
    if "|every|" in k: continue
    out=[]
    for red in ("I6","I7","I9"):
        o=cand["owned"][red]; allp=[]; allq=[]
        for est,v in o["detail"].items():
            for cl,p in v["clauses"].items():
                q=plug(cl,v) if cl.split("_")[0] in ("ratio","coverage") else p
                allp.append(p); allq.append(q)
        out.append(f"{red}: pred min {min(allp):.3f} plug min {min(allq):.3f} cleared(pred) {o['cleared']} (plug) {min(allq)>=0.9}")
    print(k, cand["cleared"]); print("   ", " | ".join(out))
print(json.dumps(c["none|weighted|+0.0"]["owned"]["I7"]["detail"]["P-ok2:ate"]["clauses"]))
