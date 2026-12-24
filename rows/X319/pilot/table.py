import glob,re,numpy as np,pandas as pd; from scipy import stats
G={}
for f in glob.glob('out/*.parquet'): G.setdefault(re.sub(r'_\d+\.parquet','',f)[4:],[]).append(f)
N={'em':'difference','lr':'log ratio','msm':'MSM','blip':'blip','lmsm':'LTMLE MSM'}; X={'0':'in sample','1':'5 folds, GLM g','2':'5 folds, known g'}
print("| estimator | law | thin rows | units | outcome | nuisances | coefficient | fits | today: coverage, SE/SD | rule: coverage, SE/SD | median df | width ratio |\n"+"| --- "*12+"|")
def key(g):
    a=re.match(r'(\w+?)_L(\d)_k(\d+)_(.*)',g).groups(); return a[0],int(a[1]),int(a[2]),a[3]
for g in sorted(G,key=key):
    a=re.match(r'(\w+?)_L(\d)_k(\d+)_c(\d)_b(\d)_x(\d)',g).groups(); D=pd.concat([pd.read_parquet(f) for f in G[g]])
    for k,x in D.groupby('k',sort=False):
        if '(intercept)' in k or '[1]' in k: continue
        t=x.psi.mean(); sd=x.psi.std(); d=np.where(x.d+1>=40,np.inf,x.d); D0=np.maximum(np.minimum(x['df'].fillna(np.inf).astype(float),d),1); h=stats.t.ppf(.975,D0)*x.se2
        c=lambda l,u:((l<=t)&(t<=u)).mean(); q=lambda s:np.sqrt((s**2).mean())/sd
        k=re.sub('.*\\[(.*)\\]',r'\1',k)
        print(f"| {N[a[0]]} | {a[1]} | {a[2]} | {'clusters' if a[3]=='1' else 'rows'} | {'binary' if a[4]=='1' else 'continuous'} | {X[a[5]]} | {k} | {len(x)} | {c(x.lo,x.hi):.3f}, {q(x.se):.3f} | {c(x.psi-h,x.psi+h):.3f}, {q(x.se2):.3f} | {x.d.median():.1f} | {(h/((x.hi-x.lo)/2)).mean():.3f} |")
