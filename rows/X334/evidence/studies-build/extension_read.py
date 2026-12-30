"""Read all suffixes before comparing with archived prefixes."""
from pathlib import Path
import pandas as pd
from scipy.stats import beta,fisher_exact
from extension import jobs,out,cache

work=cache/'extension-design'
work.mkdir(exist_ok=True)
def read(k,d):
    if k.endswith('tilt'):
        d=d.assign(name='difference')
    records=[]
    n=d.rep.nunique()
    for name,g in d.dropna(subset=['name']).groupby('name'):
        assert not g.rep.duplicated().any()
        keep=g.lost.eq(0)
        hit=keep & g.covered.eq(1)
        low=keep & ~hit & g.estimate.gt(g.truth)
        high=keep & ~hit & g.estimate.lt(g.truth)
        if name=='difference':
            assert (low[keep]==g.below[keep]).all() and (high[keep]==g.above[keep]).all()
        lost=n-int(keep.sum())
        assert (hit|low|high).sum()==n-lost
        for metric,h in zip(['coverage','below','above'],[hit.sum(),low.sum()+lost,high.sum()+lost]):
            records.append(dict(cell=k,name=name,metric=metric,n=n,lost=lost,hits=h,p=h/n,
                                lo=beta.ppf(.005,h,n-h+1) if h else 0,
                                hi=beta.ppf(.995,h+1,n-h) if h<n else 1))
    return records

def write(rows,name):
    df=pd.DataFrame(rows)
    df.to_csv(out/f'extension-{name}.csv',index=False,lineterminator='\n')
    return df

new=[]
for k in jobs:
    new+=read(k,pd.read_parquet(out/f'extension-{k}.parquet'))
    suffix=write(new,'suffix')
rows=[]
for k,(n,_) in jobs.items():
    a=pd.read_parquet(out/f'{k}.parquet')
    b=pd.read_parquet(out/f'extension-{k}.parquet')
    j=pd.concat([a,b],ignore_index=True).sort_values('rep')
    assert set(j.rep)==set(range(j.rep.nunique())) and j.rep.nunique()==j.seed.nunique()
    j.to_parquet(work/f'{k}.parquet',index=False)
    for phase,d in [('old',a),('new',b),('joined',j)]:
        for r in read(k,d):
            rows.append(dict(phase=phase,**r))
    write(rows,'rates')
df=pd.DataFrame(rows)
pairs=[]
for (k,name,metric),g in df.groupby(['cell','name','metric']):
    v=g.iloc[:2]
    p=fisher_exact(list(zip(v.hits,v.n-v.hits))).pvalue
    pairs.append(dict(cell=k,name=name,metric=metric,fisher=p,differ=p<.01))
z=write(pairs,'comparison')
print(z[z.differ].to_string(index=False))
