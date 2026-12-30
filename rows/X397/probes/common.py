import sys,warnings
if sys.argv[1]=='trial': sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,Ridge
from sklearn.dummy import DummyClassifier,DummyRegressor
from cleverly.estimators import TMLE,CTMLE
from cleverly.learners.crossfit import random_partition,Folds
warnings.simplefilter('ignore')
n=300
r=np.random.default_rng(71)
a=r.integers(2,size=n); x=r.normal(size=n)
d=pd.DataFrame(dict(a=a,x=x,y=5+x+a+r.normal(size=n),w=1.))
def fit(z=d,t=('ate',),cls=TMLE,cols={},f=None,**kw):
 opts=dict(n_folds=5,random_state=0,simultaneous=False,n_jobs=1,q_bounds=(0.,20.),g_bounds=(.05,.95),outcome_learner=LinearRegression(),treatment_learner=DummyClassifier())
 if t: opts['estimands']=t
 e=cls(**(opts|kw))
 if f is not None:
  u,l=np.unique(f,return_inverse=True)
  e._frozen_folds=(Folds(l,len(u)),); e._frozen_seeds=(0,)
 b=e.fit(z,outcome='y',treatment='a',covariates=['x']+(['s'] if 'strata' in cols else []),weights='w',**cols)
 return b.single() if hasattr(b,'single') else b
print(sys.argv[1],hasattr(TMLE,'_refuse_folds_without_a_value'))