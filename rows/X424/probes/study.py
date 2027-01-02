"""Port under the run guard before any registered draw."""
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
from cleverly.inference import _hidden,results
from cleverly.utils.quantiles import beta_quantile

R=4000
laws=('ordinary','few','reference','few_slope','extrap','extrap_slope','fold5','initial')
controls=(3,5,7)

def design():
    k=3724
    assert beta_quantile(.005,k,R-k+1)>=.92>beta_quantile(.005,k-1,R-k+2)
    p=binom.sf(k-1,R,.95)
    c=binom.cdf(k-1,R,.92)
    e=binom.cdf(k-1,R,.602)
    f=binom.cdf(k-1,R,.84)
    family=p**5*c*e*f
    print(p,c,e,f,family,binom.sf(k-1,R,.962))
    assert family>=.90
    return k

def lr():
    return LogisticRegression(C=1e6,max_iter=500)

def ix():
    return make_pipeline(PolynomialFeatures(2,interaction_only=True),lr())

def one(j,i,smoke):
    ref=j==2
    extra=j>=4
    rng=np.random.default_rng([42481979 if smoke else 42481973,j+1,i,17,91])
    w=rng.binomial(1,.5 if extra else .25,2000)
    a=rng.binomial(1,.5 if extra else .4,2000)
    cell=(w==1)&(a!=int(ref))
    r=rng.binomial(1,np.where(cell,[.65,.01,.007,.01,.002,.002,.002,.002][j],.9))
    Q=np.array([[.01,.30],[.05,.01]]) if extra else (
        np.array([[.05,.22],[.10,.10]]) if ref else np.array([[.05,.05],[.05,.22]]))
    y=rng.binomial(1,Q[a,w])
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
    ctx=nullcontext()
    if smoke and not hasattr(_hidden,'_ratio_reach'):
        if j==7:
            import reset
            ctx=patch.object(results,'attributable',side_effect=reset.bind)
        elif j not in controls:
            import surface
            surface.mode='new'
            ctx=surface.candidate()
    elif j==7:
        original=_hidden._ratio_inputs
        def initial(arm,natural,ratio,a):
            J,K,F,D,p,r,t=original(arm,natural,ratio,a)
            U=arm.predictions[0][:,a]
            return J,natural.chances[0][:,a],U,U,p,r,t
        ctx=patch.object(_hidden,'_ratio_inputs',side_effect=initial)
    elif j in controls:
        ctx=patch.object(_hidden,'_ratio_reach',return_value=0.)
    with warnings.catch_warnings(record=True) as ws,ctx as m:
        warnings.simplefilter('always')
        e=TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
               cross_fit=j>=6,n_folds=5,simultaneous=False,random_state=71,estimands=('par','paf')).fit(
               d,outcome='Y',treatment='A',delta='R',covariates=['W']).single()['paf']
        if j in controls and m is not None: assert m.called
        l,h=e.ci
        assert np.isfinite([l,h,e.std_error]).all() and l<=h
    return [j,i,e.psi,e.std_error,l,h,r[cell].sum(),(r*y)[cell].sum(),str(e.inference),
            '|'.join(sorted(set(z.category.__name__ for z in ws)))]

def run(o,s):
    assert 1<=s<=8 and hasattr(_hidden,'_ratio_reach')
    for j in range(len(laws)):
        for b in range(s-1,40,8):
            f=o/f'{j}-{b}.csv'
            if f.exists(): continue
            tmp=f.with_suffix('.tmp')
            with tmp.open('w') as t:
                csv.writer(t).writerows(one(j,i,False) for i in range(b*100,b*100+100))
            tmp.replace(f)
            print(j,b,flush=True)

def merge(o):
    k=design()
    files=list(o.glob('*/*.csv'))
    assert len(files)==320
    d=pd.concat([pd.read_csv(f,header=None) for f in files],ignore_index=True)
    d.columns='j i psi se lo hi m events status warnings'.split()
    d=d.sort_values(['j','i'])
    assert list(zip(d.j,d.i))==[(j,i) for j in range(len(laws)) for i in range(R)]
    assert np.isfinite(d.iloc[:,:8]).all().all() and (d.se>0).all() and (d.lo<=d.hi).all()
    d['truth']=np.where(d.j>=4,1-.155/.0925,np.where(d.j==2,1-.0925/.0955,1-.05/.067))
    d['below']=d.hi<d.truth
    d['above']=d.lo>d.truth
    d['hit']=~(d.below|d.above)
    d['width']=d.hi-d.lo
    d['seen']=np.select([d.m==0,d.events==0,d.events==d.m],['empty','zeros','ones'],'mixed')
    d.to_parquet('rows.parquet',index=False)
    groups=d.groupby(['j','seen']).agg({'hit':['size','sum','mean'],'below':'sum','above':'sum',
        'width':['mean','median']})
    groups.to_csv('agreement.csv')
    print(groups)
    v=d.groupby('j').agg(hits=('hit','sum'),below=('below','sum'),above=('above','sum'),
        length=('width','mean'),median=('width','median'))
    v['law']=laws
    v['lower']=[beta_quantile(.005,h,R-h+1) if h else 0. for h in v.hits]
    v['clear']=(v.hits>=k)==~v.index.isin(controls)
    v.to_csv('verdicts.csv')
    print(v)
    assert v.clear.all()

if __name__=='__main__':
    mode,*args=sys.argv[1:]
    if mode=='smoke':
        design()
        t=time.process_time()
        for j in range(len(laws)):
            for i in range(10): one(j,i,True)
            print(laws[j],time.process_time()-t,flush=True)
        seconds=time.process_time()-t
        print(seconds,seconds*400/3600)
    elif mode=='run': run(Path(args[0]),int(args[1]))
    elif mode=='merge': merge(Path(args[0]))
    else: raise ValueError(mode)
