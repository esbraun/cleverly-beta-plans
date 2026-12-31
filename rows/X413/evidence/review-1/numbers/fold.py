import numpy as np, pandas as pd, warnings
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import random_partition
from sklearn.dummy import DummyClassifier
from sklearn.base import BaseEstimator, RegressorMixin
warnings.simplefilter("ignore")
class Flat(RegressorMixin,BaseEstimator):
    def fit(self,X,y,sample_weight=None):
        self.fitted_=True
        return self
    def predict(self,X):
        return (5+np.asarray(X)[:,0])/20
r=np.random.default_rng(413)
j=np.array([v for _,v in random_partition(1000,10,seed=0)])
for k in (10,50):
    a=np.zeros((10,100),int)
    a[:5,:k]=1
    a[5:,k:]=1
    hits=[]
    for i in range(200):
        d=pd.DataFrame(dict(a=a.ravel(),x=r.normal(size=1000),
            y=(5+a+r.uniform(-1,1,a.shape)).ravel()),index=j.ravel()).sort_index()
        f=TMLE(n_folds=10,random_state=0,estimands=('ey1','ey0','ate'),
            simultaneous=False,cv_evaluation=True,targeting_scheme='fold',
            outcome_learner=Flat(),fluctuation='linear',q_bounds=(0.,20.),
            treatment_learner=DummyClassifier(strategy='uniform'),
            g_bounds=(.05,.95)).fit(d,outcome='y',treatment='a',covariates=['x']).single()
        e=f['ate']
        hits.append(e.ci[0]<=1<=e.ci[1])
    print(k,sum(hits),len(hits),e.support.label,4*98*k*(100-k)/100**3)
