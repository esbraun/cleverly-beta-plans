"""Design only until registered. Run as a module after porting."""
import csv,sys,time,warnings
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.stats import binom
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.inference import _hidden
from cleverly.utils.quantiles import beta_quantile

R=4000
laws=('ordinary','few','reference','control')
def design():
    k=3724
    assert beta_quantile(.005,k,R-k+1)>=.92>beta_quantile(.005,k-1,R-k+2)
    p=binom.sf(k-1,R,.95)
    c=binom.cdf(k-1,R,.909)
    print(p,c,1-3*(1-p)-(1-c))
    assert 3*(1-p)+(1-c)<.1
    return k

def lr():
    return LogisticRegression(C=1e6,max_iter=500)

def ix():
    return make_pipeline(PolynomialFeatures(2,interaction_only=True),lr())

def one(j,i,smoke):
    name=laws[j]
    ref=j==2
    rng=np.random.default_rng([42481979 if smoke else 42481973,j+1,i,17,91])
    w=rng.binomial(1,.25,2000)
    a=rng.binomial(1,.4,2000)
    cell=(w==1)&(a!=int(ref))
    r=rng.binomial(1,np.where(cell,[.65,.01,.007,.01][j],.9))
    y=rng.binomial(1,np.where(cell,.22,np.where(ref & (a==1),.10,.05)))
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
    with warnings.catch_warnings(record=True) as ws, (
        patch.object(_hidden,'_ratio_reach',return_value=0.) if j==3 and not smoke else nullcontext()
    ) as m:
        warnings.simplefilter('always')
        e=TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
               cross_fit=False,simultaneous=False,random_state=71,estimands=('par','paf')).fit(
               d,outcome='Y',treatment='A',delta='R',covariates=['W']).single()['paf']
        if m is not None: assert m.called
        l,h=e.ci
    return [j,i,e.psi,e.std_error,l,h,r[cell].sum(),(r*y)[cell].sum(),str(e.inference),
            '|'.join(sorted(set(z.category.__name__ for z in ws)))]

def run(o,s):
    assert 1<=s<=8
    for j in range(4):
        for b in range(s-1,40,8):
            f=o/f'{j}-{b}.csv'
            if f.exists(): continue
            tmp=f.with_suffix('.tmp')
            with tmp.open('w') as t:
                csv.writer(t).writerows(one(j,i,False) for i in range(b*100,b*100+100))
            tmp.replace(f)

def merge(o):
    k=design()
    files=list(o.glob('*/*.csv'))
    assert len(files)==160
    d=pd.concat([pd.read_csv(f,header=None) for f in files])
    d.columns='j i psi se lo hi m events status warnings'.split()
    assert sorted(zip(d.j,d.i))==[(j,i) for j in range(4) for i in range(R)]
    assert np.isfinite(d.iloc[:,:8]).all().all() and (d.se>0).all() and (d.lo<=d.hi).all()
    truth=np.where(d.j==2,1-.0925/.0955,1-.05/.067)
    d['below']=d.hi<truth
    d['above']=d.lo>truth
    d['hit']=~(d.below|d.above)
    d['width']=d.hi-d.lo
    d['seen']=np.select([d.m==0,d.events==0,d.events==d.m],['empty','zeros','ones'],'mixed')
    print(d.groupby(['j','seen']).agg({'hit':['size','mean'],'below':'sum','above':'sum',
                                      'width':['mean','median']}))
    hits=d.groupby('j').hit.sum()
    print(hits)
    assert (hits>=k).tolist()==[True,True,True,False]

if __name__=='__main__':
    mode,*args=sys.argv[1:]
    if mode=='smoke':
        design()
        t=time.process_time()
        for j in range(4):
            for i in range(10): one(j,i,True)
        print(time.process_time()-t)
    elif mode=='run': run(Path(args[0]),int(args[1]))
    elif mode=='merge': merge(Path(args[0]))
    else: raise ValueError(mode)
