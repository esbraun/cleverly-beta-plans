"""Additional readings of unchanged bootstrap streams and overrun audit."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import fisher_exact,binom,beta,betabinom
from tests.studies import x334_design as d
from threadpoolctl import threadpool_limits
threadpool_limits(1)
E=Path(__file__).resolve().parent
W=Path('../scratch/extension-design')
k='double_robustness-both_wrong'
extra=pd.read_parquet(E/'extension-overrun.parquet')
print('overrun',len(extra),extra.seconds.sum(),extra.covered.sum())
g=pd.concat([pd.read_parquet(W/f'{k}.parquet'),extra]).sort_values('rep')
assert g.rep.is_unique and g.seed.is_unique
ix=d.indices(k,len(g),1200)
v=d.moments(g.rename(columns={'std_error':'se'}),ix)
print('full control',v['discriminated'].mean(),d.within([v['ratio']]*2,.1,10).mean())
print('contrast comparison',fisher_exact([[1664,136],[767,33]]))
for slug in d.RECORDS:
    df=pd.read_parquet(E/f'extension-pass-{slug}.parquet')
    old=pd.read_csv(E/f'chance-{slug}.csv').set_index('gate').probability
    old=old[~old.index.str.contains('boundar')]
    print(slug,'change',[(k,old[k],df[k].mean()) for k in df if k in old and df[k].mean()!=old[k]])
    gates=df.iloc[:,:-1]
    weak=gates.mean().loc[lambda x:x<.99].index
    print('without weak',gates.drop(columns=weak).all(axis=1).mean())
    if slug==d.h.STUDY.slug:
        rate=[x for x in gates if '/rate_' in x]
        loss=(d.indices('root_n_and_efficiency-n_8000',2000,800)==482).any(axis=1)
        print('sampled loss',loss.sum(),'rates when complete',gates.loc[~loss,rate].mean())
        print('without rates',gates.drop(columns=rate).all(axis=1).mean())
        print('no weak rung/rate',gates.drop(columns=rate+[x for x in weak if 'n_2000' in x]).all(axis=1).mean())
        assert not gates.loc[loss,rate].any().any()
        print('without rate and loss',df.iloc[~loss,-1].mean())
        for n in (400,800,1600,3200,4000,4800,6400):
            p=1/2000
            print(n,'complete', (1-p)**n)
        for h,m,n in [(1999,2000,800)]:
            a,b=h+.5,m-h+.5
            l,u=beta.ppf([.025,.975],a,b)
            print('complete',l,u,l**n,u**n,betabinom.pmf(n,n,a,b))
print('tilt planning')
for n in [4000,8000,12000,20000,24000]:
    c=int(binom.ppf(.005,n,.98))-1
    print(n,c,binom.cdf(c,n,.964),binom.cdf(c,n,.9738))
print('floor near contrast')
for n in [800,1600,3200,4000,4800,6400]:
    print(n,binom.sf(binom.ppf(.995,n,.9),n,.9205))
