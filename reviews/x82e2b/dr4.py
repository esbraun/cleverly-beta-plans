import os, sys, time, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from cleverly import CausalStudy, PointTreatment, CounterfactualMean, DRTMLEMethod
from cleverly.validation import refute, BernoulliAdjustmentOutcome
def expit(x): return 1/(1+np.exp(-x))
class Cols(BaseEstimator, ClassifierMixin):
    def __init__(self, cols=(0,)): self.cols=cols
    def fit(self, X, y, sample_weight=None):
        X=np.asarray(X); self.m_=LogisticRegression(C=1e6,max_iter=2000).fit(X[:,list(self.cols)], y); self.classes_=self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(np.asarray(X)[:,list(self.cols)])
    def predict(self,X): return self.m_.predict(np.asarray(X)[:,list(self.cols)])
class Slow(BaseEstimator, ClassifierMixin):
    def __init__(self, const=2.0, v=(0.0,1.0)): self.const=const; self.v=v
    def fit(self, X, y, sample_weight=None):
        X=np.asarray(X); self.n_=X.shape[0]
        self.m_=LogisticRegression(C=1e6,max_iter=2000).fit(X,y); self.classes_=self.m_.classes_; return self
    def predict_proba(self, X):
        X=np.asarray(X); z=self.m_.decision_function(X)+self.const*self.n_**(-1/3)*(self.v[0]*X[:,0]+self.v[1]*X[:,1])
        p=expit(z); return np.column_stack([1-p,p])
    def predict(self,X): return (self.predict_proba(X)[:,1]>.5).astype(int)
env=os.environ.get
n=int(env("N","2000")); const=float(env("C","4")); b=[float(x) for x in env("PI","0.4,0.8,-0.8").split(",")]
v=tuple(float(x) for x in env("V","0.7071,0.7071").split(",")); ocols=tuple(int(x) for x in env("OC","2").split(","))
rng=np.random.default_rng(int(env("SEED","1")))
W=rng.normal(size=(n,2)); A=(rng.random(n)<0.5).astype(int)
pi=expit(b[0]+0.2*A+b[1]*W[:,0]+b[2]*W[:,1]); D=(rng.random(n)<pi).astype(int)
Y=(rng.random(n)<expit(-0.2+0.5*A+1.0*(W[:,0]+W[:,1]))).astype(float)
df=pd.DataFrame({"W1":W[:,0],"W2":W[:,1],"A":A,"Y":np.where(D==1,Y,np.nan),"D":D,"p1":0.5,"p0":0.5})
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W1","W2"),missingness="D",treatment_probabilities={0:"p0",1:"p1"}))
m=DRTMLEMethod(randomized=True, guard=("Q","g"), reduced_outcome_learner=make_pipeline(PolynomialFeatures(3),LinearRegression()), reduced_treatment_learner=make_pipeline(PolynomialFeatures(3),LogisticRegression(C=1e6,max_iter=3000)))
known=env("KNOWN","0")=="1"
mlearn=Cols(cols=(0,1,2)) if known else Slow(const=const,v=v)
r=st.identify(CounterfactualMean(treatment=1)).estimate(method=m, outcome_learner=Cols(cols=ocols), missingness_learner=mlearn, cross_fit=False, random_state=1)
print("fit", r.estimates)
P=BernoulliAdjustmentOutcome(intercept=-0.2, effect=0.5, adjustment_scale=float(env("S","2.0")))
t=time.time()
x=refute(r,estimand="ey1",tests=("plasmode",),simulated_outcome=P,n_replicates=int(env("R","60")),random_state=3)["plasmode"]
print("plasmode", time.time()-t, x.declared_effect, x.passed); [print(rd) for rd in x.readings]
