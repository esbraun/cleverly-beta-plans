import sys,glob,re,numpy as np,pandas as pd; from scipy import stats
G={}
for f in glob.glob('out/*.parquet'): G.setdefault(re.sub(r'_\d+\.parquet','',f)[4:],[]).append(f)
for g in sorted(G):
    if len(sys.argv)>1 and not re.search(sys.argv[1],g): continue
    D=pd.concat([pd.read_parquet(f) for f in G[g]])
    for k,x in D.groupby('k',sort=False):
        t=x.psi.mean()                                   # centred coverage: bias is not the question
        def cov(lo,hi): return ((lo<=t)&(t<=hi)).mean()
        sd=x.psi.std(); d=np.where(x.d+1>=40,np.inf,x.d); D0=np.minimum(x['df'].fillna(np.inf).astype(float),d); D0=np.maximum(D0,1)
        r=lambda s: np.sqrt((s**2).mean())/sd; m=x.se2.median()/sd
        h=stats.t.ppf(.975,D0)*x.se2; h1=stats.t.ppf(.975,D0)*x.se
        print(f"{g:24s} {k:34s} n={len(x):5d} today {cov(x.lo,x.hi):.3f} r={r(x.se):.3f} | new {cov(x.psi-h,x.psi+h):.3f} r={r(x.se2):.3f} med={m:.2f} alt r={r(x.alt):.3f} | df only {cov(x.psi-h1,x.psi+h1):.3f} d10/50={x.d.quantile(.1):.1f}/{x.d.median():.1f} width x{(h/((x.hi-x.lo)/2)).mean():.3f}", x.st.value_counts().index[0])
