"""X356: laws, learners and shared imports of the scripts here. cleverly-tmle 581e1a3a. The true slope of the effect in V is 1 in each law."""
import os,sys,warnings
os.environ["OMP_NUM_THREADS"]="1"
from multiprocessing import Pool
import numpy as np,pandas as pd
from sklearn.base import BaseEstimator,ClassifierMixin,RegressorMixin,clone
from scipy.special import expit
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.ensemble import RandomForestRegressor,RandomForestClassifier
from sklearn.tree import DecisionTreeRegressor,DecisionTreeClassifier
from cleverly.estimators import DRTMLE,TMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
CODES={"normal":((0,2),(50,60),(0,.01)),"binary":((0,2),(1,0),(1,3))}  # never the first coding itself: an exact copy of U is dropped from the design
def frame(seed,n,law,mod):
    r=np.random.default_rng(seed);w=r.normal(size=n)
    v=r.binomial(1,.3,n).astype(float) if mod=="binary" else .5*w+np.sqrt(.75)*r.normal(size=n)
    g=expit(.6*w+.4*(w**2-1)*(law=="g_wrong")+.5*v);a=r.binomial(1,g)
    y=5+.5*w+a*(1+v)+.5*v+(law=="q_wrong")*(.8*w**2+a*w*v)+r.normal(size=n)
    return pd.DataFrame(dict(Y=y,A=a,V=v,W=w,G=g))
class Fixed(BaseEstimator):
    """A primary learner that never sees the coded modifier, so its predictions are the same bits at every coding."""
    def __init__(self,model=None,drop=None): self.model=model;self.drop=drop
    def _x(self,X): return np.delete(np.asarray(X,float),self.drop,axis=1)
    def fit(self,X,y,sample_weight=None): self.fitted_=clone(self.model).fit(self._x(X),y,sample_weight=sample_weight);self.classes_=getattr(self.fitted_,"classes_",None);return self
class FixedR(RegressorMixin,Fixed):
    def predict(self,X): return self.fitted_.predict(self._x(X))
class FixedC(ClassifierMixin,Fixed):
    def predict_proba(self,X): return self.fitted_.predict_proba(self._x(X))
    def predict(self,X): return self.fitted_.predict(self._x(X))
# covariates are V (coded), U (the modifier at its first coding), W; the outcome design has the treatment first
PRIMARY=dict(outcome_learner=FixedR(LinearRegression(),1),treatment_learner=FixedC(LogisticRegression(C=np.inf),0))
def learners(kind):
    if kind=="linear": return dict(reduced_outcome_learner=LinearRegression(),reduced_treatment_learner=LogisticRegression(C=np.inf),reduced_mechanism_residual_learner=LinearRegression())
    if kind=="tree": return dict(reduced_outcome_learner=DecisionTreeRegressor(min_samples_leaf=40),reduced_treatment_learner=DecisionTreeClassifier(min_samples_leaf=40),reduced_mechanism_residual_learner=DecisionTreeRegressor(min_samples_leaf=40))
    return {}
