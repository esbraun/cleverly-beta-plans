import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE, CTMLE, DRTMLE, AdaptiveIPTW
from cleverly.riesz.engine import RieszTMLE
from cleverly.data.causal_data import CausalData

def frame(k=3):
    r=np.random.default_rng(764309)
    a=r.integers(k,size=400)
    return pd.DataFrame(dict(A=a,W=r.normal(size=400),Y=r.integers(2,size=400),S=np.arange(400)%2,wt=(a!=k-1).astype(float)))
def engine(cls=TMLE, **kw):
    options=dict(treatment_learner=LogisticRegression(),outcome_learner=LogisticRegression(),simultaneous=False,cross_fit=False,random_state=764311)
    from sklearn.linear_model import LinearRegression
    from cleverly.riesz import AnalyticRepresenter
    if cls==RieszTMLE: options.update(representer=AnalyticRepresenter())
    if cls==DRTMLE: options.update(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression())
    options.update(kw)
    return cls(**options)
def args(**kw):
    return dict(treatment='A',outcome='Y',weights='wt',covariates=['W','S'],**kw)
def show(name,x,cls=TMLE,fit=None,**kw):
    try:
        z=engine(cls,**kw).fit(x,**(fit or args())).single()
        print(name,[(k,round(e.psi,5),str(e.inference)) for k,e in z.estimates.items()][:5])
    except Exception as err:
        print(name,type(err).__name__,str(err)[:210])
if __name__=='__main__':
    warnings.simplefilter('ignore')
    for c in (TMLE,CTMLE,DRTMLE,AdaptiveIPTW,RieszTMLE):
        show(c.__name__,frame(),c)
    x=frame(2)
    show('binary',x)
    for target in ('ey0','ey1','ey_obs'):
        show(target,x,estimands=[target])
    show('ref',frame(),reference=2)
    x=frame()
    x.loc[x.S==1,'wt']=1
    show('strata',x,fit=args(strata=['S']))
    x['D']=((x.A!=2)|(x.wt==0)).astype(int)
    x.loc[x.D==0,'Y']=np.nan
    show('delta',x,fit=args(delta='D'),missingness_learner=LogisticRegression())
    x=frame()
    d=CausalData.from_frame(x,**args())
    for i in range(2):
        m=engine(cross_fit=True,n_folds=5,repeats=i+1)
        seed=tuple(m.crossfit_plan(d).seeds())[i]
        t,v=next(iter(m._folds(d,seed)))
        x['wt']=(x.A!=2).astype(float)
        x.loc[v,'wt']=1
        show(f'outer {i} n={sum((x.A==2)&(x.wt>0))}',x,cross_fit=True,n_folds=5,repeats=i+1)
    c=engine(CTMLE)
    train,test=next(iter(c._selection_partition(d,764311)))
    inner,valid=next(iter(c._nested_partition(d.subset(train),764311)))
    x['wt']=(x.A!=2).astype(float)
    x.loc[np.r_[test,train[valid]],'wt']=1
    show(f'nested n={sum((x.A==2)&(x.wt>0))}',x,CTMLE)
