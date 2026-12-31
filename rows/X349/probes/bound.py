"""Exact bounds plus independent conditional draws on each side of the cell."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import binom

d=pd.read_csv(Path(__file__).with_name('enumerate_cells.csv'))
assert len(d)==82 and not d.duplicated(['k','j']).any()
expected=.926*(.98-.96*d.k/100)+.074*(.99-.98*d.j/8)
assert np.max(abs(d.psi-expected))<1e-8
p=binom.pmf(d.k,100,.5)/256
H=.074**2/32
V=d.se**2
truthV=.926**2*.48**2/100+.074**2*.49**2/8
print('H',H,'true variance',truthV,'true fraction',.074**2*.49**2/8/truthV)
print('worst shares', (H/(V+H)).agg(['min','max']))
ok=d.lo.notna() & (H/(V+H)<=.1)
for name,keep,scale in [('A',d.lo.notna(),np.ones(len(d))),
                        ('B',ok,np.sqrt(1+H/V)),
                        ('truth SE',ok,np.sqrt(truthV/V))]:
    lo=d.psi+(d.lo-d.psi)*scale
    hi=d.psi+(d.hi-d.psi)*scale
    miss=keep&((lo>.5)|(hi<.5))
    print(name,'known added',p[keep].sum(),'known misses',p[miss].sum(),
          'coverage at most',1-p[miss].sum()/(2/256+2**-99))
    print(pd.DataFrame(dict(lo=lo,hi=hi))[d.k.eq(60)&d.j.eq(8)])
    for side in [0,8]:
        fails=set(d.k[miss&d.j.eq(side)])
        print(side,sorted(fails))
        for i in range(3):
            rng=np.random.default_rng([349,711,side,i+1])
            k=rng.binomial(100,.5,4000)
            print('credit unknown as hits',1-np.isin(k,list(fails)).mean())
