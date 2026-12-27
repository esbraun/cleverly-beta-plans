import pandas as pd,glob
from scipy.stats import norm
from scipy.optimize import brentq
c=lambda b:norm.cdf(1.96-b)-norm.cdf(-1.96-b)
print('bias at .925',brentq(lambda b:c(b)-.925,0,1),'at .90',brentq(lambda b:c(b)-.90,0,1),'cov(.329)',c(.329))
from scipy.stats import beta
for f in sorted(glob.glob('/tmp/ev/v3/cap*/*')):
    d=pd.read_parquet(f); fc='capfc' in f
    for k,g in d.groupby(['fit','est'] if fc else ['est']):
        b=g.R<.95; 
        if b.mean()<.03: continue
        r=[]
        for q in (.329,.5,.6,.66,.75):
            w=b&(g['max']>=q) if 'max' in g and not callable(g['max']) else b&(g['capmax']>=q)
            nw=w&(g['clip']<=.05)&(g.R>0); s=~w
            r.append(f"{q}: shown {s.mean():.2f} {g[s]['cov'].mean():.3f}/{g[s].open.mean():.3f} nw {nw.mean():.3f}"+(f"({g[nw]['cov'].mean():.2f})" if nw.any() else ''))
        print(f.split('/')[-1][:24],str(k)[-34:],len(g),'|'.join(r[i] for i in (0,1,3,4)))
