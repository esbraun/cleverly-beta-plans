import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, ClassifierMixin
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
rng=np.random.default_rng(0); n=500
W=rng.normal(size=(n,3)); A=rng.binomial(1,1/(1+np.exp(-W[:,0]))); Y=W[:,0]+A+rng.normal(size=n)
df=pd.DataFrame(W,columns=["w1","w2","w3"]); df["A"]=A; df["Y"]=Y
class SpyR(LinearRegression):
    def fit(self,X,y,sample_weight=None):
        print("Q fit", type(X), getattr(X,'shape',None), getattr(X,'columns',None)); return super().fit(X,y,sample_weight)
class SpyC(LogisticRegression):
    def fit(self,X,y,sample_weight=None):
        print("g fit", type(X), X.shape, getattr(X,'columns',None), np.unique(y)); return super().fit(X,y,sample_weight)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=("w1","w2","w3")))
r=st.identify(ATE(reference=0)).estimate(outcome_learner=SpyR(),treatment_learner=SpyC(),cross_fit=False,random_state=1)
print(r.to_frame().T)
