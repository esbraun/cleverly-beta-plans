"""Unmodified spot checks for both below-nominal 10-fold estimated settings.
Run inside probes. Resume by seed. Include every ATE miss and two fixed controls.
"""
from pathlib import Path
import sys,csv
sys.path.append(str(Path(__file__).resolve().parents[1]/'independent-review'))
import crossfit as c
import numpy as np
slot=sys.argv[1] if len(sys.argv)>1 else 'q100'
n={'q100':1000,'t40':500}[slot]
p=Path('misses2.csv' if slot=='q100' else 'tree_misses2.csv')
done=set()
if p.exists():
    with p.open() as f: done={int(row['seed']) for row in csv.DictReader(f)}
with p.open('a',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    if not f.tell(): w.writerow('seed error se width h0 h1 hit supported'.split())
    for part in (0,1):
        with open(f'fold{part}.csv') as src:
            for a in csv.DictReader(src):
                if (a['folds'],a['slot'],a['n'],a['known'])!=('10',slot,str(n),'0'): continue
                i=int(a['seed'])
                if i in done or (a['hit']!='0' and i not in (1,70)): continue
                row=c.one((slot,0,True,n,10000+i))
                x=row[5:12]
                y=[float(a[k]) for k in 'error se width h0 h1 hit supported'.split()]
                np.testing.assert_array_equal(x,y)
                w.writerow([i,*x])
                f.flush()
                print('exact',i,flush=True)
