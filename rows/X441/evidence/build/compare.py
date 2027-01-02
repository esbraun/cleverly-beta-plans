"""Use parity.py in both checkouts, then compare their stdout files."""
import json,sys,hashlib
a,b=[open(path).readlines() for path in sys.argv[1:]]
assert len(a)==len(b)>260
for x,y in zip(a,b,strict=True):
    if x==y:continue
    old,new=map(json.loads,(x,y))
    if old[0]=="strata" and old[1].startswith(("ey0[","ey1[")):
        oldse,lo,hi=map(float.fromhex,old[5][2:])
        newse,l,h=map(float.fromhex,new[5][2:])
        del old[5][2:],new[5][2:]
        assert old==new and newse>=oldse and l<=lo<=hi<=h
        print(*old[:2],lo,hi,l,h)
        continue
    assert old[0].startswith('repeat') and old[1] in ('ey0','ey1')
    assert len(old[5])==len(new[5])==2
    oldvar,newvar=[float.fromhex(row[5].pop()) for row in (old,new)]
    assert old==new and oldvar<newvar
    print(*old[:2],oldvar,newvar)
print('records',len(a))
for lines in (a,b):print(hashlib.sha256(''.join(lines).encode()).hexdigest())
