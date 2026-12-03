import pandas as pd, numpy as np
d=pd.read_parquet('d.parquet')
fq=d[d.first_quartile.astype(bool)]
mats={}
for sc,g in fq.groupby('scenario'):
    p=g.pivot_table(index='replicate',columns='estimand',values=['dist','q'])
    p=p.dropna()
    mats[sc]=(p['dist'].values,p['q'].values)
def E(ind_list):
    covs=np.concatenate([m.mean(0) for m in ind_list]); return np.mean(np.abs(covs-.95))
rng=np.random.default_rng(0)
def boot(f, R=None, B=400, comp_kind='global'):
    out=[]
    for b in range(B+1):
        ct=[];cc=[]
        for sc,(D,Q) in mats.items():
            n=D.shape[0]
            if R is None: idx=np.arange(n) if b==0 else rng.integers(0,n,n)
            else:
                idx=rng.integers(0,n,R)
            ct.append(D[idx]<=Q[idx]); cc.append(D[idx]<=f)
        out.append(E(cc)-E(ct))
    out=np.array(out); return out[0], np.quantile(out[1:],[.005,.995]), np.mean(out[1:]>0)
for f in [1.038,1.061,1.075]:
    pt,ci,_=boot(f)
    print(f'R=6000 f={f}: point {pt:.4f} bootstrap 99% ({ci[0]:.4f},{ci[1]:.4f})')
# crude power at smaller R: share of subsamples of size R whose own bootstrap lower bound >0 approximated by
# distribution of point estimate at R: power ~ P(point - 2.576*sd_R > 0)
for R in [2000,4000,6000]:
    for f in [1.038,1.061]:
        pts=[]
        for k in range(200):
            ct=[];cc=[]
            for sc,(D,Q) in mats.items():
                idx=rng.integers(0,D.shape[0],R); ct.append(D[idx]<=Q[idx]); cc.append(D[idx]<=f)
            pts.append(E(cc)-E(ct))
        pts=np.array(pts); sd=pts.std()
        print(f'R={R} f={f}: mean diff {pts.mean():.4f} sd {sd:.4f} share with mean-2.576sd>0 ~ {np.mean(pts-2.576*sd>0):.2f}')
