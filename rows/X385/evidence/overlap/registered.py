"""Exact candidate screen on X334 correlated seeds. Run from workspace root."""
import warnings,sys,importlib
warnings.filterwarnings('ignore')
from pathlib import Path
from collections import Counter
import numpy as np
from tests.studies import x334_fits as f
import cleverly.longitudinal.estimator as E
T=importlib.import_module("cleverly.estimators.tmle")
c=f.c
def possible(k,d):
    y=d.Y.to_numpy()
    def flat(mask):
        v=y[mask]
        return v.size and v.min()==v.max()
    if k in f.MULTI:
        a=d.A1.to_numpy()
        if k=='policy_pair':
            b=d.A2.to_numpy()
            return any(flat((a==1)&(b==j)&((d.L2.to_numpy()>-.4)==j)) for j in [0,1]) or flat((a==1)&(b==1))
        return any(flat(d[col].to_numpy()==j) for col in d if col.startswith('A') for j in [0,1])
    a=d.A.to_numpy()
    if flat(a==0) or flat(a==1): return True
    if k in c.TILTS or k=='static_pair':return False
    if k=='two_ways':
        x=d.X.to_numpy()
        return any(flat((a==j)&(p==j)) for p in [x<.4,x>.98] for j in [0,1])
    s=d.S.to_numpy()==1
    return flat((a==0)&s) or flat((a==1)&~s)
def suppress(*a,**k):
    v=arms(*a,**k)
    if k.get('hits') is not None:k['hits'].clear()
    return v
real=E._level_details
arms=T._arms_read_by_code
def pair(d,k):
    go=f.fitted if k in f.LAWS else c._fit_longitudinal if k in f.MULTI else c._fit_point
    e,t=go(*d)
    if e.supplies_inference:return 'shown'
    E._level_details=lambda *a,**kw:()
    T._arms_read_by_code=suppress
    try:o,t=go(*d)
    finally:E._level_details=real;T._arms_read_by_code=arms
    if not o.supplies_inference:return 'prior_'+o.inference
    a,b=(x._record for x in o.components)
    if o.interval_scale!='skew_t' or not a.compatible(b) or a.identical(b):return 'reject_'+o.interval_scale
    return ('gap' if o._added!=o._hidden else 'paid' if o._added else 'zero')+str(int(o.ci[0]<=t<=o.ci[1]))
if __name__=='__main__':
    out=Path(__file__).with_suffix('.out')
    done=out.read_text().splitlines() if out.exists() else []
    for cell in sorted(f.cells(c.STUDY.slug),key=lambda x:x.label not in ['half_hidden','low_correlation','two_ways']):
        k=cell.label
        for start in range(0,cell.count,250):
            key=f'{k} {start} '
            if any(x.startswith(key) for x in done):continue
            counts=Counter()
            for i in range(start,start+250):
                seed=cell.seed(i)
                d=f.sample(k,seed) if k in f.LAWS else c._sample(k,cell.n,seed)
                counts[pair(d,k) if possible(k,d[0]) else 'clear']+=1
            with out.open('a',newline='\n') as h:print(key+str(dict(counts)),file=h)
        print(k,flush=True)
