"""Exact predictive count gates and approximate continuous sensitivity."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binom,betabinom,beta,norm,t
E=Path(__file__).resolve().parent
W=Path('../scratch/extension-design')
rows=[]
def save():
    pd.DataFrame(rows).to_csv(E/'extension-sensitivity.csv',index=False,lineterminator='\n')
def count(label,k,m,n,bound,upper=False):
    a,b=k+.5,m-k+.5
    p=k/m
    lo,hi=beta.ppf([.025,.975],a,b)
    c=int(binom.ppf(.005 if upper else .995,n,bound))+(-1 if upper else 1)
    calc=binom.cdf if upper else binom.sf
    arg=c if upper else c-1
    mean=(betabinom.cdf if upper else betabinom.sf)(arg,n,a,b)
    rows.append(dict(label=label,measure='coverage',m=m,n=n,limit=bound,passing=c,
                     estimate=p,lo=lo,hi=hi,chance=calc(arg,n,p),average=mean,
                     at_lo=calc(arg,n,lo),at_hi=calc(arg,n,hi)))
    save()
def continuous(label,d,n,ratio):
    x=(d.estimate-d.truth).to_numpy()
    s=d['se' if ratio else 'std_error'].to_numpy()
    rng=np.random.default_rng(np.random.SeedSequence([33419401,*label.encode()]))
    def statistic(y,z):
        return (z if ratio else y).mean(-1)/y.std(-1,ddof=1)
    theta=statistic(x,s)
    # Influence SD for mean SE over SD or standardized bias.
    u=(x-x.mean())/x.std()
    influence=((s-s.mean())/x.std() if ratio else u)-theta*(u*u-1)/2
    scale=influence.std(ddof=1)
    samples=[]
    for _ in range(100):
        ix=rng.integers(len(x),size=(100,len(x)))
        samples.extend(statistic(x[ix],s[ix]))
    lo,hi=np.quantile(samples,[.025,.975])
    width=scale/np.sqrt(n)
    half=norm.ppf(.995)*width if ratio else t.ppf(.995,n-1)/np.sqrt(n)
    l,r=(.93,1.07) if ratio else (-.25,.25)
    def chance(center):
        return norm.cdf((r-half-center)/width)-norm.cdf((l+half-center)/width)
    rows.append(dict(label=label,measure='ratio' if ratio else 'bias',m=len(x),n=n,
                     estimate=theta,lo=lo,hi=hi,chance=chance(theta),average=chance(np.asarray(samples)).mean(),
                     at_lo=chance(lo),at_hi=chance(hi),scale=scale,half=half))
    save()

rates=pd.read_csv(E/'extension-rates.csv')
for r in rates.query("phase=='joined' and metric=='coverage'").itertuples():
    if r.cell.endswith('tilt'):
        for n in [4000,8000,12000,20000,40000]:
            count(r.cell,r.hits,r.n,n,.98,True)
        count(r.cell,r.hits,r.n,4000,.985,True)
    if r.cell.startswith('root') and not r.cell.endswith('1000'):
        for n in [800,1600,3200,4800,6400]:
            count(r.name,r.hits,r.n,n,.90)
        d=pd.read_parquet(W/(r.cell+'.parquet'))
        continuous(r.name,d[d.name==r.name],800,False)
d=pd.read_parquet(E/'multinode.parquet')
for name in ['risk_regimen[policy @ t=2]','ate_regimen[always vs never @ t=1]']:
    g=d[d.name==name]
    k=((g.lower<=g.truth)&(g.truth<=g.upper)&g.lost.eq(0)).sum()
    for n in [2400,4000,4800,7200]:
        count(name,k,1000,n,.90)
for name in ['risk_regimen[always @ t=3]','ate_regimen[always vs never @ t=3]']:
    for n in [15600,24000,32000,48000]:
        continuous(name,d[d.name==name],n,True)
# All four slopes failed exactly on samples containing the sole missing fit.
m=2000
a,b=1999.5,1.5
lo,hi=beta.ppf([.025,.975],a,b)
for n in [400,800,1600]:
    rows.append(dict(label='all four rates',measure='complete at 8000',m=m,n=n,
                     estimate=1999/m,lo=lo,hi=hi,chance=(1999/m)**n,
                     average=betabinom.pmf(n,n,a,b),at_lo=lo**n,at_hi=hi**n))
for study in ['hazard-time-varying-multinode','correlated-contrast-interval']:
    f=pd.read_csv(E/f'extension-chance-{study}.csv')
    for r in f.query('probability<.99 or before<.99').itertuples():
        a=2000-r.failures+.5
        b=r.failures+.5
        lo,hi=beta.ppf([.025,.975],a,b)
        rows.append(dict(label=study+'/'+r.gate,measure='simulation',m=2000,estimate=r.probability,
                         average=a/(a+b),lo=lo,hi=hi))
save()
