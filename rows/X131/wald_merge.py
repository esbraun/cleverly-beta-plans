import numpy as np
from scipy import stats
exec(open('rows/X131/wald_pilot.py').read().split('rng=np.random.default_rng(1)')[0])
def merged(c,ev_bins,m):
    cnt=np.bincount(ev_bins,minlength=B)
    groups=[];cur=[];acc=0
    for k in range(B):
        cur.append(k);acc+=cnt[k]
        if acc>=m: groups.append(cur);cur=[];acc=0
    if cur:
        if groups: groups[-1]+=cur
        else: groups=[cur]
    G=np.column_stack([c[:,g].sum(1) for g in groups]); width=np.array([len(g)/B for g in groups])
    if G.shape[1]<2: return np.nan,1
    n=G.shape[0]; d=G.mean(0)[:-1]-width[:-1]; z=G[:,:-1]-width[:-1]; S=z.T@z/n
    w,V=np.linalg.eigh(S); keep=w>1e-10*w.max(); q=V[:,keep].T@d
    return stats.chi2.sf(n*np.sum(q**2/w[keep]),keep.sum()),G.shape[1]
rng=np.random.default_rng(7)
for n in (500,1000,4000):
 for r in (0.5,2.0,4.0,8.0):
  out={m:[] for m in (5,10,20)}; ng={m:[] for m in out}
  for _ in range(500):
    x=rng.normal(size=n); T=rng.exponential(1/np.exp(0.5*x)); C=rng.exponential(1/(r*np.exp(0.5*x)))
    t=np.minimum(T,C); d=(T<=C)
    S=np.exp(-np.exp(0.5*x)*t); c=contrib(np.where(d,S,0.0),S); eb=np.minimum((S[d]*B).astype(int),B-1)
    for m in out: p,g=merged(c,eb,m); out[m].append(p); ng[m].append(g)
  print(n,r,{m:(round(float(np.nanmean(np.array(v)<0.05)),3),float(np.median(ng[m]))) for m,v in out.items()},flush=True)
