import json,glob,sys,math
P=sys.argv[1]
for f in sorted(glob.glob(P+"/*.jsonl")):
    rows=[json.loads(l) for l in open(f)]
    n=len(rows)
    if not n: continue
    out=[f.split('/')[-1],n]
    for run in ("survival","censoring"):
        for k in ("global","hgb","lin"):
            ps=[r[f"{run}_{k}_p"] for r in rows if r[f"{run}_{k}_p"] is not None]
            out.append(f"{run[:4]}-{k}:{sum(p<0.05 for p in ps)/len(ps):.3f}")
        ts=[r[f"{run}_hgb_t"] for r in rows]
        m=sum(ts)/n; v=sum((t-m)**2 for t in ts)/(n-1)
        out.append(f"hgb_t mean {m:.2f} sd {math.sqrt(v):.2f}")
    print(*out)
