"""In-memory rev 2 prototype and sequential, restartable paired screen."""
from pathlib import Path
import inspect
import os
import sys
import numpy as np
import retry
from threadpoolctl import threadpool_info

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'independent-plan-review'))
import coverx, cover

def guard(v, m, s, b):
    rho = np.finfo(float).eps * np.max(abs(v) + 1 + np.exp(v))
    u = (v-m)/s
    slope = sum(j*b[j]*u**(j-1) for j in range(1,len(b)))
    return rho, rho*np.max(abs(slope))/s

def record(v, m, s, b, a, z, eta):
    rho, noise = guard(v,m,s,b)
    retry.audit.append((s, np.max(abs(z@a-eta)), noise, rho))
    if not (s > 16*rho and noise <= 1e-8):
        raise retry.p.DataError('input rounding')
    if not np.isfinite(a).all():
        raise retry.p.DataError('conversion')

retry.audit = []
retry.record = record
source = inspect.getsource(retry.fit)
line = next(t for t in source.splitlines() if "raise p.DataError('conversion')" in t)
exec(source.replace(line,'    record(v,m,s,b,a,z[pos],eta)'),retry.__dict__)

def kernel():
    pools = [(p['architecture'],p['num_threads']) for p in threadpool_info() if p['internal_api']=='openblas']
    print(pools,flush=True)
    name = os.environ['OPENBLAS_CORETYPE']
    assert pools and all(k.lower()==name.lower() and t==1 for k,t in pools)
    return name

# cross fit, law, centre, slope, rows, covariates, seeds
settings = [(1,'bin',-4,.1,4000,1,800),(1,'bin',-4,0,4000,1,400),
            (1,'bin',-3,.05,4000,1,400),(1,'bin',-2,0,1000,3,500),
            (0,'scaled',-7,.1,400,1,1000),(1,'scaled',-7,.1,400,1,400),
            (0,'scaled',-4,.1,400,1,1000),(0,'bin',-4,.1,4000,1,1000),
            (0,'bin',-4,0,4000,3,1000),(0,'bin',-2,0,1000,3,1000),
            (0,'bin',-4,.1,1000,2,1000)]

def simulate():
    path = here / ('amend-'+kernel()+'.csv')
    if not path.exists():
        path.write_text('law,seed,k,gap,noise,err,se,covered,status\n',newline='\n')
    done = {tuple(map(int,t.split(',')[:2])) for t in path.read_text().splitlines()[1:]}
    with path.open('a',newline='\n') as f:
        for j,(cross,*args,n) in enumerate(settings):
            for i in range(n):
                if (j,i) in done: continue
                retry.audit.clear()
                k,e,se,c,status = (coverx if cross else cover).one(*args,i)
                gap,noise = (max((a[h] for a in retry.audit),default=0.) for h in (1,2))
                print(j,i,k,gap,noise,e,se,float(c),status.replace(',',' '),file=f,sep=',',flush=True)
                if i%100==0: print(j,i,status,flush=True)
if __name__=='__main__':
    simulate()
