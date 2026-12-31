import csv,sys,json,subprocess,hashlib
from collections import defaultdict
sys.path.append("driver/rows/X385/replay")
import replay,streams,worker
def plan(rev):
    data=subprocess.check_output(["git","-c","safe.directory=*","-C","driver","show",rev+":rows/X385/replay/shards.csv"])
    d=defaultdict(list)
    for s in csv.DictReader(data.decode().splitlines()): d[s["study"]].append(s)
    return d
a,b=map(plan,sys.argv[1:])
assert a.keys()==b.keys()
jobs=replay.shards()
print(len(a),sum(map(len,a.values())),sum(map(len,b.values())),len(jobs),sum(float(s["expected_hours"]) for s in jobs),replay.cap(),sorted(set(s["study"] for s in jobs)))
def expand(slug,parts):
    keys={}
    for s in parts:
        lo,hi=int(s["start"]),int(s["end"])
        count=known=0
        for i,p,k,seed,l,rows in streams.binding(slug,lo,hi):
            token=(p,i,tuple(sorted({(r["family"],r["cell"]) for r in rows})))
            assert token not in keys and lo<=i<hi
            keys[token]=hashlib.sha256(json.dumps([worker.stable(k),seed,[] if p else streams.outputs(l,k),rows],default=worker.convert,sort_keys=True).encode()).digest()
            count+=1
            known+=slug=="thin-node-supplement" or any(r["state"]=="closed" for r in rows)
        assert count==int(s["keys"]),(s,count)
        if known!=int(s["known"]): print("known",slug,lo,known,s["known"])
    return keys
total=0
for slug in a:
    x=expand(slug,a[slug])
    assert x==expand(slug,b[slug]),slug
    total+=len(x)
    if a[slug]!=b[slug]:
        groups=defaultdict(list)
        for p,i,c in x: groups[p,c].append(i)
        assert all(sorted(z)==list(range(400)) for z in groups.values())
        print(slug,len(groups),len(x))
print("equal",total,"duplicates 0")
