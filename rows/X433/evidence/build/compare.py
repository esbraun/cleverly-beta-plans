import ast,json
from pathlib import Path
root=Path(__file__).parent
count=0
for old,new in zip(*( (root/f).read_text().splitlines() for f in ('base.txt','build.txt')),strict=True):
    if old.startswith('['):
        assert new==old
    elif old.startswith('{'):
        a,b=map(json.loads,(old,new))
        for k in a:
            if k not in ('ci_lower','ci_upper','std_err') or route in ('cluster','single'):
                assert a[k]==b[k],k
    else:
        j,route,key,*_=old.split()
        assert old.split('[')[0]==new.split('[')[0]
        if old!=new:
            assert key in ('par','paf') and route!='cluster'
            def limits(s):
                return list(map(float.fromhex,ast.literal_eval(s[s.index('['):])))
            l,u=limits(old)
            low,high=limits(new)
            assert low<=l and high>=u
            count+=1
            print(j,route,key,'widened')
print('unchanged',80-count,'wider',count)
