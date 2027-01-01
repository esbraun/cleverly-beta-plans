import json,sys
from collections import Counter,defaultdict
stats=defaultdict(Counter)
seen=set()
for line in sys.stdin:
    (a,f,z,j,l),i,rows=json.loads(line)
    cell=(a,f,z,j,l)
    assert (cell,i) not in seen
    seen.add((cell,i))
    flags=set()
    for r in rows:
        if "lost" in r:
            stats[str((cell,r["name"]))]["lost"]+=1
            stats["loss"][r["lost"]]+=1
            continue
        e=r["eff"]
        b=[(u,v) for _,u,v in r["counts"] if u is not None or v is not None]
        h=min((u for u,v in b if u is not None),default=None)
        s=max((v for u,v in b if v is not None),default=None)
        code={c[0] for c in r["codes"]}
        poor="poor_overlap" in code
        old="few_clusters" in code
        new=e<20
        g=("?" if h is None else str(int(h<12)))+("?" if s is None else str(int(s>1)))
        y=r["hit"]
        q=r["kind"]
        if y is not None and not code-{"few_clusters"}:
            for rule,mark in zip(("none","cap","20","today","oracle"),(False,old and new,new,old,old and not y)):
                if not mark:
                    stats[rule]["silent"]+=1
                    stats[rule]["miss"]+=1-y
        for key in (str((cell,r["name"])),(cell,r["name"],e<20,e<40,g,old,poor),"all",("joint",e<20,g),("kind",q,e<20,poor),("design",a,f,z,j),
                    ("rule",old,new),("outcome",a,e<20,poor)):
            d=stats[str(key)]
            d["rows"]+=1
            if y is None: continue
            d["shown"]+=1
            d["hit"]+=y
            d["marked"]+=old
            d["only"]+=code=={"few_clusters"}
            d["onlyMiss"]+=(not y and code=={"few_clusters"})
            d["miss"]+=1-y
            d["other"]+=bool(code-{"few_clusters"})
        if y is not None:
            flags.add("shown")
            if old: flags.add("marked")
            if old!=new: flags.add("change20")
            if code=={"few_clusters"}: flags.add("only")
        if "cases" in sys.argv and y is not None and (old!=new or (not y and not poor)):
            print("case",a,f,z,j,i,r["name"],e,h,s,y,old,sorted(code))
    stats["fits"].update(flags)
    stats["fits"]["requested"]+=1
for k,d in sorted(stats.items()): print(k,dict(d))
if "merge" in sys.argv:
    from screen import cells
    assert len(seen)==720000 and all((c,i) in seen for c in cells(1) for i in range(3000))
