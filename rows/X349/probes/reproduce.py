"""Run from the workspace root with tmle/src and tmle on PYTHONPATH."""
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LongitudinalData, LTMLE
from cleverly.msm import MSM

def design(label, h, data):
    b,c = (np.asarray(data[k], float) for k in ('B','C'))
    s=float('always' in str(label))
    return np.column_stack([z*g for z in (np.ones(len(b)),b,c,b*c) for g in (1-s,s)])

def fit(seed, cost=True, risk=.05, n=600, modify=None, **kwargs):
    r=np.random.default_rng(seed)
    a,d=r.binomial(1,.5,(2,n)).astype(float)
    r.normal(size=n)
    u=r.uniform(0,2,n)
    b,c=[r.binomial(1,q,n)*1. for q in (.5,.3)]
    f=pd.DataFrame(dict(B=b,C=c,A=a,D=d,Y=r.binomial(1,risk,n)*(u if cost else 1.)))
    if modify: modify(f,r)
    data=LongitudinalData.from_frame(f,outcome='Y',treatment=['A','D'],baseline=['B','C'],
        time_varying=[[],[]], **{k:v for k,v in [('weights','WT'),('id','ID')] if v in f})
    m=MSM(design=design,terms=tuple('c%d%s'%(j,g) for j in range(4) for g in 'na'),
          design_kind='known',link='identity')
    opts=dict(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
              treatment_learner=LogisticRegression(),n_folds=1,random_state=0,
              simultaneous=False,msm=m)
    if cost: opts.update(q_bounds=(0,2))
    return LTMLE({'never':0,'always':1},**(opts|kwargs)).fit(data)

effect=np.kron([1,.5,.3,.15],[-1.,1.])
mean=np.kron([1,.5,.3,.15],[1.,0.])
def read(res, a=effect):
    return res.contrast(lambda x:a@x,list(res.estimates),gradient=lambda x:a)

def shift(f,r):
    f['Y']+=.5

if __name__=='__main__':
    for cost,inside in [(True,False),(False,False),(True,True)]:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            res=fit(0,cost,modify=shift, q_bounds=(0,3)) if inside else fit(0,cost)
            e=read(res)
            print(cost, list(res.estimates),e)
            print(e.psi,e.inference,e.support.label,e.plugin_std_error)
            print([str(x.message) for x in w])
