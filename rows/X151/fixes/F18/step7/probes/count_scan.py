import glob,numpy as np,collections,json
from pathlib import Path
R=Path('<scratch>/allu')
g=collections.defaultdict(list)
for p in R.rglob('*.npz'): g[p.parent.name].append(p)
tot=0
for c,ps in sorted(g.items()):
    ds=[np.load(p,allow_pickle=False) for p in sorted(ps)]
    A={f:np.concatenate([d[f] for d in ds]) for f in('lab','c_fac','c_lab','lo','hi','truth','raw_ic','raw_lo','raw_hi','df','psi')}
    m=json.loads(str(ds[0]['meta'])) if c=='ct_equal100' else None
    if m: print(m.keys())
    for j in range(A['lab'].shape[1]):
        z={k:v[:,j] for k,v in A.items()}
        s=z['c_fac']<2
        if s.any() or ((z['lab']==1)&(z['c_lab']>=(24))).any():
            cov=(z['lo']<=z['truth'])&(z['truth']<=z['hi'])
            rc=(z['raw_lo']<=z['truth'])&(z['truth']<=z['raw_hi'])
            l=z['lab']==1
            print(c,j,len(l),'c_fac<2:',s.sum(),'labelled of those',(s&l).sum(),'| cov supp',round(cov[~l].mean(),4),'cov lab',round(cov[l].mean(),4),'raw cov lab',round(rc[l].mean(),4),'raw supp',round(rc[~l].mean(),4))
