import json,sys,numpy as np
for f in sys.argv[1:]:
    rows=[json.loads(l) for l in open(f) if l.startswith("{")]
    if not rows: continue
    r=np.array([x["ratio"] for x in rows]); c=np.mean([x["cov"] for x in rows]); e=np.array([x["err"] for x in rows])
    print(f.split("/")[-1], len(rows), "ratio q25/med/q75 %.3f %.3f %.3f"%tuple(np.quantile(r,[.25,.5,.75])), "share<0.8 %.2f share<1 %.2f"%((r<0.8).mean(),(r<1).mean()), "cover %.2f bias %.3f"%(c,e.mean()))
