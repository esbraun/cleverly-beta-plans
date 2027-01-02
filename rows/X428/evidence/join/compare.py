import math,json
from pathlib import Path
def read(name):
    return [json.loads(line) for line in Path(__file__).with_name(name+'.jsonl').read_text().splitlines()]
def same(x,y):
    if isinstance(x,list) and isinstance(y,list):
        return len(x)==len(y) and all(same(i,j) for i,j in zip(x,y))
    if isinstance(x,float) and isinstance(y,float):
        return x==y or abs(x-y)<=1e-12 or (math.isnan(x) and math.isnan(y))
    return x==y
count=[0,0]
changes={}
for b,s,j in zip(read('base'),read('side'),read('tmle'),strict=True):
    assert b[:3]==j[:3]==s[:3]
    group,mode,option=j[:3]
    for col in (3,4):
        assert b[col].keys()==j[col].keys()==s[col].keys()
        for k,v in j[col].items():
            count[col-3]+=1
            key=k.split('/')[-1].split('[')[0]
            tilt=col==4 and not k.startswith('0.0/')
            owner=b if key in ('par','paf') and not tilt else s
            if not same(v,owner[col][k]): print('MISMATCH',j[:3],k,v[:6],owner[col][k][:6])
            if not same(b[col][k],s[col][k]):
                why=('BASE' if owner is b else 'side',key,'tilt' if tilt else 'reported' if col==3 else 'zero',group)
                changes[why]=changes.get(why,0)+1
            if tilt and group and key in ('par','paf'):
                assert same(b[col][k],v) and same(s[col][k],v)
    if not j[5]==b[5]==s[5]:print('warnings',j[:3],[[a for a,_ in x[5]] for x in (b,s,j)])
print('rows',count)
for k,v in sorted(changes.items()):print(*k,v)
