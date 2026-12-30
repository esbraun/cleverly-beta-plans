from pathlib import Path
import json
from collections import Counter
D=Path(__file__).parent
def load(p):return [json.loads(line) for line in p.read_text().splitlines()]
total=Counter()
for p in sorted(D.glob("*.tmle.jsonl")):
    q=p.with_name(p.name.replace(".tmle.",".base."))
    if not q.exists():continue
    c=Counter()
    for (key,digest,est),(key0,digest0,old) in zip(load(p),load(q)):
        assert key==key0
        c["draws"]+=1
        c["different_output"]+=digest!=digest0
        c["different_objects"]+=est!=old
        c["records"]+=len(est)
        for a,b in zip(est,old):
            for field,u,v in zip(("name","psi","status","label","row","available"),a,b):
                if u!=v:c[field]+=1
            c["gains"]+=a[-1] and not b[-1]
            c["losses"]+=b[-1] and not a[-1]
    print(p.stem.split('.')[0],dict(c))
    total.update(c)
print("total",dict(total))
if (D/"bits-base.json").exists() and (D/"bits-tmle.json").exists():
    a,b=[json.loads((D/f"bits-{tree}.json").read_text()) for tree in ("base","tmle")]
    assert a.keys()==b.keys()
    for route,old in a.items():
        now=b[route]
        print(route,len(now),"point differences",sum(old[k][0]!=v[0] for k,v in now.items()),"record differences",sum(old[k]!=v for k,v in now.items()))
    points=changed=gains=losses=0
    def shown(v):
        return len(v)==7 or (len(v)==5 and v[1]!='nan')
    for name,old in a.items():
        now=b[name]
        assert old.keys()==now.keys()
        for k,v in old.items():
            assert v[0]==now[k][0],(name,k)
            if name.endswith('_var') or name in ('dynamic_fixed','stochastic_fixed'):
                assert v==now[k],(name,k)
            gains+=shown(now[k]) and not shown(v)
            losses+=shown(v) and not shown(now[k])
            changed+=v!=now[k]
            points+=1
    print("points",points,"changed records",changed,"interval gains",gains,"interval losses",losses)

if (D/"options-tmle.json").exists() and (D/"options-base.json").exists():
    a,b=[json.loads((D/f"options-{tree}.json").read_text()) for tree in ("base","tmle")]
    assert len(a)==32 and a.keys()==b.keys()
    n=changed=0
    for key,old in a.items():
        assert isinstance(old,dict) and old.keys()==b[key].keys()
        for k,v in old.items():
            w=b[key][k]
            assert v[0]==w[0]
            if key[0]=='0' or k.startswith('ey1'):assert v==w,(key,k,v,w)
            n+=1
            changed+=v!=w
    print('options pairs',len(a),'points',n,'record changes',changed)
