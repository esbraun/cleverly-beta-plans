import pandas as pd, numpy as np
d=pd.read_parquet('d.parquet')
d['fq']=d.first_quartile.astype(bool)
mats={}
for sc,g in d.groupby('scenario'):
    g=g.assign(col=g.estimand+'|'+g.fq.astype(str))
    p=g.pivot_table(index='replicate',columns='col',values=['dist','q']).dropna()
    isfq=np.array([c.endswith('True') for c in p['dist'].columns])
    mats[sc]=(p['dist'].values,p['q'].values,isfq)
fqm=d.q[d.fq].mean(); lm=d.q[~d.fq].mean(); allm=d.q.mean()
rng=np.random.default_rng(2)
def run(kind,R=None,B=300):
    res=[]
    for b in range(B+1):
        ct=[];cc=[]
        for sc,(D,Q,isfq) in mats.items():
            n=D.shape[0]; idx=np.arange(n) if b==0 else rng.integers(0,n,n if R is None else R)
            f = allm if kind=='global' else np.where(isfq,fqm,lm)[None,:]
            ct.append((D[idx]<=Q[idx]).mean(0)); cc.append((D[idx]<=f).mean(0))
        ct=np.concatenate(ct); cc=np.concatenate(cc)
        res.append(np.mean(abs(cc-.95))-np.mean(abs(ct-.95)))
    res=np.array(res); return res[0],np.quantile(res[1:],[.005,.995])
for k in ['global','time-indexed']:
    pt,ci=run(k); print(f'all 72 rows, comparator {k}: diff {pt:.4f} 99% ({ci[0]:.4f},{ci[1]:.4f})')
