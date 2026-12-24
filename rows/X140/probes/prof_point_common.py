import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly.data import CausalData
class L0(ClassifierMixin,BaseEstimator):
    def fit(self,X,y,sample_weight=None):
        self.m_=LogisticRegression(C=1.0,max_iter=50).fit(X[:,-5:],y,sample_weight); self.classes_=self.m_.classes_; return self
    def predict_proba(self,X): return self.m_.predict_proba(X[:,-5:])
def make(n,p,seed=1):
    rng=np.random.default_rng(seed); W=rng.normal(size=(n,p)); b=np.r_[.5,-.4,.3,np.zeros(p-3)]
    A=rng.binomial(1,1/(1+np.exp(-W@b))); Y=rng.binomial(1,1/(1+np.exp(-(-.5+.6*A+W@b*.8))))
    df=pd.DataFrame(W,columns=[f"w{i}" for i in range(p)]); df["A"]=A; df["Y"]=Y
    return CausalData.from_frame(df,outcome="Y",treatment="A",covariates=[f"w{i}" for i in range(p)])
