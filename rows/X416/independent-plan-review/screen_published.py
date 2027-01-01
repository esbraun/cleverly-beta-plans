# published properties.csv of every study: does coverage (the truthiness route) agree with the exact limits (the sum route)?
import pandas as pd, numpy as np, pathlib, collections
from cleverly.utils.quantiles import beta_quantile as q
def cp(k,n,c):
    a=(1-c)/2; return (0. if k==0 else float(q(a,k,n-k+1))),(1. if k==n else float(q(1-a,k+1,n-k)))
tot=0;no=[]
for p in sorted(pathlib.Path('tests/canonical').rglob('properties.csv')):
    if p.stat().st_size<5: print('EMPTY',p); continue
    d=pd.read_csv(p,low_memory=False)
    if not {'coverage','coverage_ci_lower','coverage_ci_upper','replicates'}<=set(d): no.append(p.parent.name); continue
    for stat in('coverage','rejection'):
        col='coverage' if stat=='coverage' else 'rejection_rate'
        if not {col,stat+'_ci_lower',stat+'_ci_upper'}<=set(d): continue
        for _,r in d.iterrows():
            try: n=int(r.replicates); x=float(r[col]); l,u=float(r[stat+'_ci_lower']),float(r[stat+'_ci_upper'])
            except Exception: continue
            if not np.isfinite([x,l,u]).all(): continue
            tot+=1; k=x*n
            if abs(k-round(k))<1e-4*max(1,1) and any(np.allclose(cp(round(k),n,c),(l,u),atol=2e-6) for c in(.99,.95,.995,.999)): continue
            print(p.parent.name,stat,r.get('property'),r.get('cell'),n,x,l,u,r.get('passed'))
print('cells checked',tot,'no such columns',len(no),no)
