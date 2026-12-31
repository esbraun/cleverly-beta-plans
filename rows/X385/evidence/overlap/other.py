"""Design proof on all MTP seeds. Follower screen on hazard seeds, refit candidates."""
import warnings,hashlib
warnings.filterwarnings('ignore')
from pathlib import Path
import numpy as np
from tests.studies import x334_fits as f
from prototype import eligible
import cleverly.longitudinal.estimator as E
out=Path(__file__).with_suffix('.out')
done=out.read_text().splitlines() if out.exists() else []
def save(*args):
    with out.open('a',newline='\n') as h: print(*args,file=h)

for cell in f.cells(f.m.STUDY.slug):
    if any(x.startswith(cell.key+' ') for x in done):continue
    cfg=f.m.TWINS[cell.label][0] if cell.family=='primary' else f.mp.config_of(cell.family,cell.label)
    assert cfg.kind in {'pricing','pricing_property','pricing_learned','boundaries'}
    seeds=hashlib.sha256()
    for i in range(cell.count): seeds.update(f'{cell.seed(i)}\n'.encode())
    save(cell.key,cell.count,cfg.kind,cfg.tau,'only continuous doses',seeds.hexdigest())

def scan(d):
    live=True
    for j in range(1,4):
        y=d['Y'+str(j)].to_numpy()
        a=d['A'+str(j)].to_numpy()
        live=live&(a==(d['W1' if j==1 else 'L'+str(j)].to_numpy()>0))
        for name,m in [('rule',live),('policy',True)]:
            obs=m&np.isfinite(y)
            if not np.any(y[obs]==1) or not np.any(y[obs]==0):continue
            for k in range(1,j+1):
                ak=d['A'+str(k)].to_numpy()
                for v in (0,1):
                    vals=y[obs&(ak==v)]
                    if len(vals) and np.ptp(vals)==0:yield name,j
def check(cell,d,hits):
    label=cell.fit or 'multinode'
    config=cell.config or 'both_correct'
    est=f.h._estimator(label,config,False)
    def fit():return est.fit(d,**f.h.law.LAW.columns())
    r=fit()
    real=E._level_details
    E._level_details=lambda *a,**kw:()
    try:s=fit()
    finally:E._level_details=real
    return [(n,j,r[f.h.contrast_name(n,j)].inference,eligible(s[f.h.contrast_name(n,j)])) for n,j in sorted(hits)]
for cell in f.cells(f.h.STUDY.slug):
    for start in range(0,cell.count,250):
        if any(x.startswith(cell.key+' '+str(start)+' ') for x in done): continue
        stop=min(start+250,cell.count)
        found={}
        for i in range(start,stop):
            d=f.h.law.LAW.draw(cell.n,cell.seed(i))
            hits=set(scan(d))
            if hits:found[i]=check(cell,d,hits)
        save(cell.key,start,stop,found)
    print(cell.key,flush=True)
