"""Shared law and oracle learners for X150 probes."""
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin

def expit(x): return 1/(1+np.exp(-x))
def logit(p): return np.log(p/(1-p))

P = 6  # covariates
def g_true(W):  # P(A=1|W)
    return np.clip(expit(0.6*W[:,0]-0.5*W[:,2]+0.3*W[:,4]), 0.08, 0.92)
def g_multi(W):  # 3 arms
    s=np.column_stack([np.zeros(len(W)),0.5*W[:,0]-0.2,-0.4*W[:,2]+0.1])
    e=np.exp(s); return e/e.sum(1,keepdims=True)
def Q_bin(a,W):
    return expit(-0.4+0.7*a+0.8*W[:,0]-0.5*W[:,1]+0.4*a*W[:,3])
def Q_cont(a,W):
    return 1.0+1.5*a+W[:,0]-0.7*W[:,1]**2+0.5*a*W[:,3]

def draw(n, seed, outcome="binary", arms=2):
    rng=np.random.default_rng(seed)
    W=rng.normal(size=(n,P))
    if arms==2:
        A=rng.binomial(1,g_true(W))
    else:
        G=g_multi(W); u=rng.random(n); A=(u[:,None]>G.cumsum(1)).sum(1)
    if outcome=="binary":
        Y=rng.binomial(1,Q_bin(A,W)).astype(float)
    else:
        Y=Q_cont(A,W)+rng.normal(size=n)
    df=pd.DataFrame(W,columns=[f"w{j}" for j in range(P)]); df["A"]=A; df["Y"]=Y
    return df

COV=tuple(f"w{j}" for j in range(P))

class OracleQ(BaseEstimator, ClassifierMixin):
    """Design is [A, W...]; predicts truth."""
    def __init__(self, kind="binary", amult=1.0, arms=2): self.kind=kind; self.amult=amult; self.arms=arms
    def fit(self,X,y,sample_weight=None):
        X=np.asarray(X,float); self.classes_=np.unique(y); self.n_features_in_=X.shape[1]; return self
    def _m(self,X):
        X=np.asarray(X,float)
        if self.arms==3:  # multi-arm one-hot [1(A=1), 1(A=2), W, extra...]
            a=X[:,0]+2*X[:,1]; W=X[:,2:2+P]
        else:
            a=X[:,0]; W=X[:,1:1+P]
        return Q_bin(a,W) if self.kind=="binary" else Q_cont(a,W)
    def predict_proba(self,X):
        p=self._m(X); return np.column_stack([1-p,p])
    def predict(self,X):
        return self._m(X)

class OracleQReg(OracleQ, RegressorMixin):
    """Continuous oracle. The library trains the outcome learner on (Y - lo)/(hi - lo) for
    q_bounds=(lo, hi), so the oracle predicts on that scale when bounds are given."""
    _estimator_type="regressor"
    def __init__(self, kind="continuous", amult=1.0, arms=2, bounds=None): self.kind=kind; self.amult=amult; self.arms=arms; self.bounds=bounds
    def predict(self,X):
        m=self._m(X)
        if self.bounds is None: return m
        lo,hi=self.bounds; return (m-lo)/(hi-lo)
    def fit(self,X,y,sample_weight=None):
        X=np.asarray(X,float); self.n_features_in_=X.shape[1]; return self

class OracleG(BaseEstimator, ClassifierMixin):
    def __init__(self, arms=2): self.arms=arms
    def fit(self,X,y,sample_weight=None):
        self.classes_=np.unique(y); self.n_features_in_=np.asarray(X).shape[1]; return self
    def predict_proba(self,X):
        W=np.asarray(X,float)[:,:P]
        if self.arms==2:
            p=g_true(W); return np.column_stack([1-p,p])
        return g_multi(W)
    def predict(self,X): return self.predict_proba(X).argmax(1)
