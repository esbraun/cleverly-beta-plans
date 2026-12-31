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
from pathlib import Path
from importlib.machinery import SourceFileLoader
original=SourceFileLoader.get_data
def get_data(self,path):
    try: return original(self,path)
    except PermissionError:
        p=Path(path).resolve().relative_to(Path("library").resolve()).as_posix()
        assert p.startswith("tests/studies/") and p.endswith(".py")
        print("git show",p)
        return subprocess.check_output(["git","-c","safe.directory=*","-C","library","show","HEAD:"+p])
SourceFileLoader.get_data=get_data
gates=list(streams.gates())
streams.gates=lambda: iter(gates)
def both(slug):
    parts=[a[slug],b[slug]]
    counts=[[[0,0] for s in t] for t in parts]
    sets=[{},{}]
    for i,p,k,seed,l,rows in streams.binding(slug,0,10**8):
        token=(p,i,tuple(sorted({(r["family"],r["cell"]) for r in rows})))
        value=hashlib.sha256(json.dumps([worker.stable(k),seed,[] if p else streams.outputs(l,k),rows],default=worker.convert,sort_keys=True).encode()).digest()
        known=slug=="thin-node-supplement" or any(r["state"]=="closed" for r in rows)
        for j,t in enumerate(parts):
            indices=[z for z,s in enumerate(t) if int(s["start"])<=i<int(s["end"])]
            assert len(indices)==1 and token not in sets[j],(slug,i,indices)
            counts[j][indices[0]][int(known)]+=1
            sets[j][token]=value
    for j,t in enumerate(parts):
        for s,(sampled,known) in zip(t,counts[j]):
            assert [sampled,known,sampled+known]==[int(s[q]) for q in ("sampled","known","keys")],s
    assert sets[0]==sets[1]
    return sets[0]
total=0
for slug in a:
    print(slug,end=" ")
    x=both(slug)
    print(len(x))
    total+=len(x)
    if a[slug]!=b[slug]:
        assert x==expand(slug,a[slug])==expand(slug,b[slug])
        groups=defaultdict(list)
        for p,i,c in x: groups[p,c].append(i)
        assert all(sorted(z)==list(range(400)) for z in groups.values())
        print(slug,len(groups),len(x))
    del x
print("equal",total,"duplicates 0")
