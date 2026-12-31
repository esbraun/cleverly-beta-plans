"""Exact probability bounds from witnessed releases. Full fits on central counts."""
from cells import *
from pathlib import Path
import csv

def collect():
    warnings.simplefilter('ignore')
    path=Path(__file__).with_suffix('.csv')
    keys=set()
    if path.exists():
        with path.open() as f:
            keys={(int(x['j']),int(x['k'])) for x in csv.DictReader(f)}
    start=time.process_time()
    with path.open('a',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        if not keys: out.writerow('j k old new psi se lo hi share'.split())
        for j in (8,0):
            for k in range(30,71):
                if (j,k) in keys: continue
                old,e=check(k,j)
                assert ci(old) is None and abs(e.psi-old.psi)<1e-12
                lo,hi=ci(e) or (np.nan,np.nan)
                out.writerow([j,k,old.inference,e.inference,e.psi,e.plugin_std_error,
                              lo,hi,e.deciding[0].silent_share if e.deciding else None])
                f.flush()
            print(j,time.process_time()-start,flush=True)
    return pd.read_csv(path)

def report(d):
    p=binom.pmf(d.k,100,.5)/256
    added=d.lo.notna()
    hit=(d.lo<=.5)&(d.hi>=.5)
    total=2/256+2**-99
    print('mass',p[added].sum(),'miss',p[added&~hit].sum(),
          'coverage upper',1-p[added&~hit].sum()/total)
    print(d[added&~hit].groupby('j').k.agg(['min','max']))
if __name__=='__main__': report(collect())
