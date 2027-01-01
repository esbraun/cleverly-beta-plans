"""Two-node LTMLE(msm=), per-term cells of V, coarse rare pilot: nodes solved under last and not under best."""
import warnings
import numpy as np,pandas as pd
from sklearn.dummy import DummyClassifier,DummyRegressor
from sklearn.base import BaseEstimator,ClassifierMixin,RegressorMixin
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
class C(ClassifierMixin,BaseEstimator):
    def fit(s,X,y,sample_weight=None): s.classes_=np.arange(2);return s
    def predict_proba(s,X): p=s.p(X);return np.column_stack([1-p,p])
    def p(s,X): return np.where(np.asarray(X,float)[:,0]==2,.015,.25)
class R(RegressorMixin,BaseEstimator):
    def fit(s,X,y,sample_weight=None): return s
    def predict(s,X): return np.where(np.asarray(X,float)[:,0]==2,.03,.4)
def go(seed,it,rule,plain):
    r=np.random.default_rng([11,seed]);n=300;v=r.integers(0,3,n)
    y1=r.binomial(1,np.choose(v,[.2,.3,.15]));y2=np.where(y1==1,1,r.binomial(1,.2,n))
    d=pd.DataFrame(dict(V=v,A=r.binomial(1,.5,n),Y1=y1,Y2=y2,C1=1,C2=1))
    def design(label,h,x):
        c=np.eye(3)[np.asarray(x['V']).astype(int)];a=float(str(label)=='treat');return np.column_stack([c*a,c*(1-a)])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        res=LTMLE({'treat':1,'control':0},n_folds=1,msm=MSM(design=design,terms=tuple('abcdef'),design_kind='known',link='logit'),
         outcome_learner=DummyClassifier() if plain else C(),pseudo_learner=DummyRegressor() if plain else R(),treatment_learner=DummyClassifier(),censoring_learner=DummyClassifier(),
         step_bound=.5,stopping=rule,iterate=it,max_iter=400).fit(d,treatment='A',outcome=['Y1','Y2'],baseline=['V'],censoring=['C1','C2'],time_varying=[[],[]])
    return res,sum('onverge' in str(type(x.category))+x.category.__name__ for x in w)
if __name__=='__main__':
    for plain in(False,True):
      for rule in('relative','scaled_var'):
        out=[]
        for s in range(6):
            (b,wb),(l,wl)=go(s,'best',rule,plain),go(s,'last',rule,plain)
            E=lambda r:np.array([e.psi for e in r.estimates.values()])
            out.append((wb,wl,float(np.abs(E(b)-E(l)).max())))
        print('plain' if plain else 'pilot',rule,out)
