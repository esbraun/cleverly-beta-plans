import json,sys,collections
import numpy as np
rows=[json.loads(l) for l in open(sys.argv[1])]
by=collections.defaultdict(list)
for r in rows: by[(r["law"],r["n"])].append(r)
for key,rs in sorted(by.items()):
    print(key,len(rs),"truth max",np.round([r["truth_max"] for r in rs],1),"E r2",np.round(np.mean([r["truth_second"] for r in rs]),2),"bayes",np.round(np.mean([r["bayes_risk"] for r in rs]),4))
    for name in rs[0]["names"]:
        m=[r["members"][name] for r in rs]
        ex=[np.mean(r["extra"][name]) for r in rs if r["extra"][name]]
        print(f"  {name:24s} risk {np.mean([x['risk'] for x in m]):.4f} mse {np.median([x['mse'] for x in m]):.4f} second {np.median([x['second'] for x in m]):.3f} max {np.median([x['max'] for x in m]):.1f} secs {np.mean([r['secs'][r['names'].index(name)] for r in rs]):.0f}", np.round(ex,3) if ex else "")
    for s in rs[0]["stacks"]:
        m=[r["stacks"][s] for r in rs]
        print(f"  [{s:12s}] mse {np.median([x['mse'] for x in m]):.4f} second {np.median([x['second'] for x in m]):.3f} max {np.median([x['max'] for x in m]):.1f} w {np.round(np.mean([x['weights'] for x in m],0),2)}")
