"""Compare the saved output of baseline, parity and panel."""
import json,sys
from pathlib import Path
def rows(name,core):
    return [s.split() for s in Path(name+'.log').read_text().split(core+'\n')[1].split('Sandybridge\n')[0].splitlines() if s.startswith(('0 ','-4 ','-7 ','-9 '))]
for core in sys.argv[1:]:
    def load(tree):
        return json.loads(Path('parity-'+tree+'-'+core+'.log').read_text().splitlines()[-1])
    a,b=load('base'),load('tmle')
    same=[k for k in a if a[k]==b[k]]
    print(core,len(same),'unchanged',same)
    for k in a:
        if k in same: continue
        print(k,a[k][0],b[k][-1])
        assert a[k][0]=='DataError' and len(b[k][0])==64
    assert all(len(b['binary'+str(i)][0])==64 for i in range(10))
    base,panel=rows('baseline',core),rows('panel',core)
    assert len(base)==len(panel)==12
    assert base==[[r[0],r[1],r[3]] for r in panel]
    print('raw',sum(int(r[2]) for r in panel),'retry',sum(int(r[3]) for r in panel),'worst',max(float(r[4]) for r in panel))
