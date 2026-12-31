import numpy as np, pandas as pd, warnings
from scipy.special import expit, ndtr
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly import CausalStudy, PointTreatment, ConditionalContrast
from cleverly.bases import Modifiers

x=np.array([.1,1.,3.])
s=np.r_[-x,x]
e=expit(2*s)
h=np.cross(x*(expit(2*x)-.5),np.ones(3))
q=np.c_[1-e,e]*.5
wrong=q*(1+.84*np.tile(h/h.max(),2))[:,None]
def J(m): return np.mean(s*s*e*(1-e)*m.sum(1))

class Fixed(ClassifierMixin, BaseEstimator):
    def fit(self,X,y,**kw):
        self.classes_=np.arange(2)
        return self
    def predict_proba(self,X):
        X=np.asarray(X)[:,::-1]
        i=np.abs(X[:,0,None]-s).argmin(1)
        assert np.all(s[i]==X[:,0])
        p=wrong[i,X[:,1].astype(int)]
        return np.c_[1-p,p]

def run(n=24000):
    rng=np.random.default_rng(392)
    i=rng.integers(6,size=n)
    a=rng.integers(2,size=n)
    d=pd.DataFrame(dict(S=s[i],A=a,Y=rng.binomial(1,q[i,a]),p0=.5,p1=.5))
    study=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=("S",),treatment_probabilities={0:"p0",1:"p1"}))
    return study.identify(ConditionalContrast(Modifiers(["S"]))).assess_score("S",computed_from=["S"],score_kind="external",scale="log_ratio",outcome_learner=Fixed(),cross_fit=False,random_state=392)
if __name__=="__main__":
    print(J(q),J(wrong),J(q)/J(wrong),2*ndtr(1.96*J(q)/J(wrong))-1)
    with warnings.catch_warnings(record=True) as caught:
        z=run()
    print([str(w.message) for w in caught])
    for _,name,b in z.rows(): print(name,b.psi,b.plugin_std_error,b.support.label,b.inference,b.std_error,b.ci)
    a=np.c_[e,e-1]
    ic=-s[:,None,None]*((a*wrong).sum(1)[:,None,None]+2*a[:,:,None]*(np.arange(2)-wrong[:,:,None]))/J(q)
    se=np.sqrt((np.stack([1-q,q],2)*ic**2).sum()/12/24000)
    print(se,b.std_error/se)
