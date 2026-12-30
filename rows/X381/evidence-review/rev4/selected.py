from pathlib import Path
import sys
s=Path('scratch/rare.py').read_text().split('for i in range(2000')[0]
s=s.replace('if abs(gap)>.10:', 'if True:').replace('d.Y[x!=0].sum()', 'd.groupby("A").Y.apply(lambda y:y[x[y.index]!=0].sum()).tolist()')
if 'today' in sys.argv:
 s=s.replace('from attack import *','ec=c.ec;ec._pair_lost=lambda *a:None\nfrom attack import *').replace('p=c.target.pooled','p=None').replace('slope=np.mean','slope=None if p is None else np.mean')
exec(s)
for i in [2009,2014]:one(i)

