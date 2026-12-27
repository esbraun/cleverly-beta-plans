import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pandas as pd
from joblib import Parallel,delayed
from ablm import V,run
if __name__=='__main__':
    t=pd.DataFrame(sum(Parallel(4)(delayed(run)(l,s) for l in sys.argv[2].split(',') for s in range(int(sys.argv[1]))),[]))
    if 'err' in t: print(t.err.value_counts().head(3))
    t=t[t.coef>=0]; rows=[]
    for (l,c),d in t.groupby(['law','coef']):
        d=d[d.shown.astype(bool)]; cv=d['cov'].astype(float); q=lambda m:f"{m.sum()}:{cv[m].mean():.3f}" if m.any() else '0'
        rows.append(dict(law=l,coef=c,shown=q(d.se>-1),**{k:q(d['c%g'%i]>.1) for i,k in enumerate(V)}))
    print(pd.DataFrame(rows).to_string(index=False))
