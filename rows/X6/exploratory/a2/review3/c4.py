# Repeat review 3 checks. Run c1.py first (writes d.parquet).
import pandas as pd, numpy as np
from scipy import stats
d=pd.read_parquet('d.parquet')
d['fq']=d.first_quartile.astype(bool)
d['time']=d.estimand.str.extract(r't=([0-9.]+)')[0].astype(float)
d['tq']=d.groupby('scenario').time.rank(method='dense').astype(int)  # 1,2,3 = quartile
d['col']=d.estimand
allm=d.q.mean(); qm={k:d.q[d.tq==k].mean() for k in (1,2,3)}
print('mean q/z all %.4f by quartile %s'%(allm,{k:round(v,4) for k,v in qm.items()}))
mats={}; cols={}
for sc,g in d.groupby('scenario'):
    D=g.pivot_table(index='replicate',columns='col',values='dist').dropna()
    Q=g.pivot_table(index='replicate',columns='col',values='q').loc[D.index,D.columns]
    tq=g.drop_duplicates('col').set_index('col').tq.loc[D.columns].values
    mats[sc]=(D.values,Q.values,tq); cols[sc]=list(D.columns)
rng=np.random.default_rng(7)
# placebo: permute q across fits and rows of the whole family (pooled), fixed seed
allq=np.concatenate([Q.ravel() for D,Q,tq in mats.values()])
perm=rng.permutation(allq); off=0; P={}
for sc,(D,Q,tq) in mats.items():
    P[sc]=perm[off:off+Q.size].reshape(Q.shape); off+=Q.size
def covs(kind,idx,sc):
    D,Q,tq=mats[sc]
    if kind=='t': return (D[idx]<=Q[idx]).mean(0)
    if kind=='shipped': return (D[idx]<=1.0).mean(0)
    if kind=='global': return (D[idx]<=allm).mean(0)
    if kind=='timeidx': return (D[idx]<=np.array([qm[k] for k in tq])[None,:]).mean(0)
    if kind=='placebo': return (D[idx]<=P[sc][idx]).mean(0)
    if kind.startswith('f'): return (D[idx]<=float(kind[1:])).mean(0)
def E(kind,idxs,mask=None):
    c=[];m=[]
    for sc in mats:
        c.append(covs(kind,idxs[sc],sc)); m.append(mats[sc][2])
    c=np.concatenate(c); m=np.concatenate(m)
    sel=np.ones_like(m,bool) if mask is None else np.isin(m,mask)
    return np.mean(np.abs(c[sel]-.95))
def boot(a,b,mask=None,B=300,R=None):
    full={sc:np.arange(mats[sc][0].shape[0]) for sc in mats}
    pt=E(a,full,mask)-E(b,full,mask); out=[]
    for _ in range(B):
        idx={sc:rng.integers(0,mats[sc][0].shape[0],mats[sc][0].shape[0] if R is None else R) for sc in mats}
        out.append(E(a,idx,mask)-E(b,idx,mask))
    return pt,np.quantile(out,[.005,.995])
full={sc:np.arange(mats[sc][0].shape[0]) for sc in mats}
for k in ['t','shipped','global','timeidx','placebo']:
    print('%-8s E all %.4f  q1 %.4f  q2 %.4f  q3 %.4f'%(k,E(k,full),E(k,full,[1]),E(k,full,[2]),E(k,full,[3])))
print('\n-- clause family (all rows)')
for a,b in [('global','t'),('global','placebo'),('placebo','t'),('global','timeidx'),('timeidx','t')]:
    pt,ci=boot(a,b); print(f'E({a})-E({b}): {pt:.4f} 99% ({ci[0]:.4f},{ci[1]:.4f})')
print('\n-- within a quartile, t vs a constant at its own mean q/z')
for k in (1,2,3):
    pt,ci=boot('f%.6f'%qm[k],'t',mask=[k]); print(f'quartile {k} (factor {qm[k]:.4f}): E(const)-E(t) {pt:.4f} 99% ({ci[0]:.4f},{ci[1]:.4f})')
pt,ci=boot('f%.6f'%(d.q[~d.fq].mean()),'t',mask=[2,3]); print(f'later rows pooled (factor {d.q[~d.fq].mean():.4f}): {pt:.4f} 99% ({ci[0]:.4f},{ci[1]:.4f})')
print('\n-- treated cause 2, first quartile, coverage at the global 1.038 factor')
for sc,(D,Q,tq) in mats.items():
    j=[i for i,c in enumerate(cols[sc]) if c.startswith('cif_regimen[treated, cause2') and tq[i]==1][0]
    print(sc, 'global %.3f  t %.3f  shipped %.3f'%((D[:,j]<=allm).mean(),(D[:,j]<=Q[:,j]).mean(),(D[:,j]<=1).mean()))
print('\n-- power of the clause E(global)-E(t)>0 over all rows, by R (share of 200 subsamples with pt-2.576sd>0)')
for R in (2000,4000,6000):
    pts=[]
    for _ in range(200):
        idx={sc:rng.integers(0,mats[sc][0].shape[0],R) for sc in mats}
        pts.append(E('global',idx)-E('t',idx))
    pts=np.array(pts); sd=pts.std(); print(f'R={R}: mean {pts.mean():.4f} sd {sd:.4f} power~{np.mean(pts-2.576*sd>0):.2f}')
print('\n-- harm control: true coverage p, power that the 99% lower bound exceeds 0.98')
for p in (0.985,0.9875,0.99):
    for R in (2000,4000,6000,8000,10000,12000):
        x=stats.binom.ppf(np.linspace(0,1,1)[0]+0,1,1) if False else None
        k=np.arange(0,R+1); ph=k/R; lb=ph-2.576*np.sqrt(ph*(1-ph)/R)
        pw=stats.binom.pmf(k,R,p)[lb>0.98].sum()
        print(f'p={p} R={R}: power {pw:.2f}')
