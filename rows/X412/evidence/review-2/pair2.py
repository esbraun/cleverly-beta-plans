import numpy as np,pandas as pd,warnings
from scipy.stats import binom as B,beta,t
from scipy.special import logit
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
n=40000
w=np.array([.75,.25])
g=np.array([.094,.10])
m=np.array([.1,.8])
r=np.random.default_rng(412)
x=np.repeat(g,[30000,10000])
a=np.zeros(n,int)
y=r.integers(2,size=n)
for start,k,j in [(0,2820,282),(30000,1000,800)]:
 a[start:start+k]=1
 y[start:start+k]=0
 y[start:start+j]=1
from sklearn.base import BaseEstimator,ClassifierMixin
class Score(ClassifierMixin,BaseEstimator):
 def fit(self,X,y,sample_weight=None):
  self.classes_=np.array([0,1])
  return self
 def predict_proba(self,X):
  p=np.asarray(X)[:,0]
  return np.c_[1-p,p]
f=TMLE(cross_fit=False,estimands=("ey1",),outcome_by_arm=True,
 outcome_learner=DummyClassifier(),treatment_learner=Score(),
 g_bounds=(.1,.9),calibrate_propensity=False,random_state=1).fit(
 pd.DataFrame(dict(X=x,A=a,Y=y)),outcome="Y",treatment="A",covariates=["X"]).single()
e=f["ey1"]
print(e.psi,e.std_error,e.ci,e.effective_df)
q=1082/3820
for k,j,s in [(2820,282,.75),(3820,1082,1)]:
 l,u=beta.ppf(.025,j,k-j+1),beta.ppf(.975,j+1,k-j)
 print(l,u,s*max(q-l,u-q)/np.sqrt(1+k*q))
 if s<1: L,U=l,u
p=w@g
k=np.arange(3100,4551)[:,None]
h=np.arange(100,2001)/k
v=np.maximum(h*(1-h),1e-12)
z=t.ppf(.975,k-1)*np.sqrt(k*(k+1)/(k-1)/(.01*n*(n-1)*v))
def cov(d):
 b=(w*g)@d/p
 ok=(h<.95)&(abs(logit(h.clip(.01,.99))-logit(w@d))<=z)
 lo=100+ok.argmax(1)[:,None]
 hi=2000-ok[:,::-1].argmax(1)[:,None]
 assert np.all(ok.sum(1)[:,None]==hi-lo+1)
 c=float(((B.cdf(hi,k,b)-B.cdf(lo-1,k,b))*B.pmf(k,n,p)).sum())
 print(np.round([w@d,b,c,B.cdf(359,400,c)],6))
for d in [m,[L,q],[(L+q)/2,q],[q,q],[L,.8],[U,.8]]: cov(d)


