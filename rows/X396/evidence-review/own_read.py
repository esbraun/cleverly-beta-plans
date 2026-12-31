import json,glob,collections,numpy as np
g=collections.defaultdict(list)
for f in glob.glob("o_*.txt"):
    for l in open(f): r=json.loads(l); g[r["law"],r["form"]].append(r)
for k,v in sorted(g.items()):
    ok=[r for r in v if r["status"]=="ok"]; m=lambda n:np.array([r[n] for r in ok],float); s=m("psi").std(ddof=1)
    print(*k,len(ok),"of",len(v),"deciding rows %.0f main %.3f fix %.3f T>0 %.2f SE/SD %.2f->%.2f width med %.2f p90 %.2f max %.2f"%(np.median(m("rows")),m("main").mean(),m("fix").mean(),m("T").mean(),m("se0").mean()/s,m("se").mean()/s,np.median(m("w")),np.quantile(m("w"),.9),m("w").max()))
