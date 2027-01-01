"""Compare exact marks to the archive, replacing discrepant controls with local PART3."""
from pathlib import Path
import json, os
from collections import Counter
root=Path(os.environ['W'])
def read(name):
    return dict(map(json.loads,(root/name).read_text().splitlines()))
old=read('records')
now=read('fresh')
local=read('control')
assert set(local)=={k for k in now if now[k]!=old[k]}
print(len(now),'cases',len(local),'different from archive',sum(now[k]==v for k,v in local.items()),'match local PART3 exactly')
diffs=Counter()
for k,prev in local.items():
    if now[k]==prev: continue
    print(k)
    for a,b in zip(prev,now[k],strict=True):
        assert a[:4]==b[:4],k
        for field in (4,5):
            x,y=a[field],b[field]
            if x==y: continue
            if sorted(x,key=str)==sorted(y,key=str):
                print(a[0],'order only')
                diffs['order']+=1
                continue
            minus=[v for v in x if v not in y]
            plus=[v for v in y if v not in x]
            print(a[0],minus,'->',plus)
            diffs.update({c[0] if field==4 else 'note' for c in minus+plus})
print(diffs)
