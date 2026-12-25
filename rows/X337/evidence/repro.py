"""Wide declared q_bounds or rare binary outcome: bias of a cross-fitted TMLE with fixed nuisances."""
import sys, warnings, numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, ClassifierMixin
from joblib import Parallel, delayed
from cleverly.estimators.tmle import TMLE
C=0.; 
class Q(RegressorMixin, BaseEstimator):
    def __init__(self, lo=0., rng=1., kind="cost"): self.lo=lo; self.rng=rng; self.kind=kind
    def fit(s,X,y,sample_weight=None): s.n_features_in_=X.shape[1]; return s
    def predict(s,X):
        X=np.asarray(X,float); a,w=pick(X)
        return (qfun(a,w,s.kind)-s.lo)/s.rng
class QC(ClassifierMixin, Q):
    def fit(s,X,y,sample_weight=None): s.classes_=np.array([0.,1.]); s.n_features_in_=X.shape[1]; return s
    def predict_proba(s,X): p=Q.predict(s,X); return np.c_[1-p,p]
    def predict(s,X): return (Q.predict(s,X)>.5).astype(float)
class G(ClassifierMixin, BaseEstimator):
    def __init__(self, wrong=True): self.wrong=wrong
    def fit(s,X,y,sample_weight=None): s.classes_=np.array([0.,1.]); s.n_features_in_=np.shape(X)[1]; return s
    def predict_proba(s,X):
        w=np.asarray(X,float)[:,0]; p=np.full(len(w),.5) if s.wrong else gfun(w); return np.c_[1-p,p]
    def predict(s,X): return (s.predict_proba(X)[:,1]>.5).astype(float)
def pick(X):
    # treatment is the column with values in {0,1} only
    b=[j for j in range(X.shape[1]) if np.isin(X[:,j],(0.,1.)).all()]
    a=X[:,b[0]] if b else X[:,0]; o=[j for j in range(X.shape[1]) if j!=(b[0] if b else 0)]
    return a, X[:,o[-1]]
def gfun(w): return 1/(1+np.exp(-w))
def qfun(a,w,kind):
    m=np.exp(6.5+1.2*w+.4*a)
    return m if kind=="cost" else np.minimum(m*1e-6,.5)
def draw(n,kind,seed):
    r=np.random.default_rng(seed); w=np.clip(r.normal(size=n),-3,3); a=(r.random(n)<gfun(w)).astype(float)
    m=qfun(a,w,kind)
    y=m*r.gamma(2.,.5,n) if kind=="cost" else (r.random(n)<m).astype(float)
    return pd.DataFrame(dict(Y=np.minimum(y,2.9e5) if kind=="cost" else y,A=a,W=w))
def one(n,kind,B,wrong,seed,**kw):
    d=draw(n,kind,seed)
    if kind=="cost": q=Q(0,B,kind); kw=dict(q_bounds=(0,B),**kw)
    else: q=QC(0,1,kind)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        res=TMLE(outcome_learner=q,treatment_learner=G(wrong),n_folds=2,random_state=1,**kw).fit(d,outcome="Y",treatment="A",covariates=["W"]).single()
    out=[]
    for k in ("ey1","ey0","ate"):
        e=res[k]
        out+= [getattr(e,"psi",getattr(e,"estimate",np.nan)), getattr(e,"se",getattr(e,"std_error",np.nan))]
    return out+[len(ws)], res, ws
if __name__=="__main__":
    w=np.clip(np.random.default_rng(0).normal(size=10**7),-3,3)
    for kind in("cost","rare"):
        t={k:qfun(v,w,kind).mean() for k,v in (("ey1",1.),("ey0",0.))}; t["ate"]=t["ey1"]-t["ey0"]
        for B in ((3e5,1e6,1e7) if kind=="cost" else (1,)):
            for wrong in (True,False):
                R=np.array(Parallel(4)(delayed(lambda s: one(50000,kind,B,wrong,s)[0])(s) for s in range(24)))
                print(kind,B,"g wrong" if wrong else "g right", {k:(f"truth {t[k]:.6g}",f"bias/se {(R[:,2*i].mean()-t[k])/R[:,2*i+1].mean():.2f}", f"cover {np.mean(abs(R[:,2*i]-t[k])<1.96*R[:,2*i+1]):.2f}") for i,k in enumerate(t)},"warn",R[:,-1].max(),flush=True)
