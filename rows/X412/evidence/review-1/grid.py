import numpy as np,pandas as pd,warnings
from sklearn.base import BaseEstimator,ClassifierMixin
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
class Score(ClassifierMixin,BaseEstimator):
 def fit(self,X,y,sample_weight=None):
  self.classes_=np.array([0,1])
  return self
 def predict_proba(self,X):
  p=np.asarray(X)[:,0]
  return np.c_[1-p,p]
r=np.random.default_rng(412)
x=np.repeat([.04,.09,.1],[50,12000,8000])
a=np.zeros(len(x),int)
y=r.integers(2,size=len(x))
for p,k in zip([.04,.09,.1],[1,854,76]):
 i=np.flatnonzero(x==p)[:round(p*(x==p).sum())]
 a[i]=1
 y[i]=0
 y[i[:k]]=1
f=TMLE(cross_fit=False,estimands=("ey1",),outcome_by_arm=True,
 outcome_learner=DummyClassifier(),treatment_learner=Score(),
 g_bounds=(.1,.9),calibrate_propensity=False,random_state=1).fit(
 pd.DataFrame(dict(X=x,A=a,Y=y)),outcome="Y",treatment="A",covariates=["X"]).single()
e=f["ey1"]
print(e.psi,e.std_error,e.ci,e.interval_scale,e.effective_df)
print(np.unique(f.nuisance.propensity.values[:,1]),np.unique(f.nuisance.outcome.arms[1]))
