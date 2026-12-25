# Run from a cleverly-tmle checkout, with its environment. It imports a helper of tests/unit.
import sys,warnings; sys.path.insert(0,'.')
import numpy as np,pandas as pd
from tests.unit.test_replicate_projection_fits import longitudinal, quiet
from cleverly.longitudinal import LTMLE, LongitudinalData
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.dummy import DummyRegressor
from joblib import Parallel, delayed
P=.1
def one(seed,cont,n=600,k=12):
    warnings.simplefilter('ignore')
    r=np.random.default_rng(seed)
    v=np.zeros(n); v[:k]=1
    x=r.normal(size=n)
    f=pd.DataFrame(dict(V=v,X=x,A=r.binomial(1,.5,n)*1.,A2=r.binomial(1,.5,n)*1.))
    f['Y']=r.binomial(1,np.where(v==1,P,.5))*r.uniform(0,2,n)
    truth=P-.5
    d=LongitudinalData.from_frame(f,outcome='Y',treatment=['A','A2'],baseline=['V','X'],time_varying=[[],[]])
    def des(label,h,data):
        V=np.asarray(data['V'],float); dose={'never':0.,'always':1.}[next(t for t in('never','always') if t in str(label))]
        c=[np.ones_like(V),np.full_like(V,dose),V]+([np.asarray(data['X'],float)] if cont else [])
        return np.column_stack(c)
    m=MSM(design=des,terms=('1','d','v')+(('x',) if cont else ()),design_kind='known',link='identity')
    res=LTMLE({'never':0,'always':1},outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,q_bounds=(0,2),msm=m).fit(d)
    e=next(e for nme,e in res.estimates.items() if '[v]' in nme)
    if not e.supplies_inference: return cont,(f.Y[:k]==0).all(),e.inference,np.nan,np.nan
    lo,hi=e.ci
    zero=(f.Y[:k]==0).all()
    return cont,zero,e.inference,np.sqrt(e.variance),lo<=truth<=hi
R=Parallel(4)(delayed(one)(s,c) for c in(True,False) for s in range(150))
t=pd.DataFrame(R,columns='cont zero status se cover'.split())
print(t.groupby(['cont','zero','status']).agg(n=('zero','size'),se=('se','median'),cover=('cover','mean')))
