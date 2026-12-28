"""Per-unit missing mass from the fit's own weights: u_i(t)=sum_{k<=t} W_{i,k-1} sum_a q_k(a|H_i) 1{no follower holds (h_i,a)}."""
import numpy as np
from cleverly.longitudinal import sequential as S
from late import *
from sklearn.base import BaseEstimator,ClassifierMixin,RegressorMixin
def unit_mass(data,plan,fit,h=None,tilt=False):
    n=data.n; ow=np.asarray(data.weights,float); pos=ow>0; m=plan.masks(data); code=np.zeros(n,int); out=[]
    h=h or fit.horizon
    for k in range(1,h+1):
        L=len(data.treatment_levels[k-1]); obs=np.nan_to_num(data.node_codes(k)).astype(int)
        q=np.zeros((n,L)); p=fit.policy[k-1] if fit.policy else None
        if plan.is_tilt_node(k): q=np.asarray(p) if tilt else q
        elif p is not None: q=np.asarray(p,float)
        else: q[np.arange(n),np.nan_to_num(plan.arm(k)).astype(int)]=1
        if k==1: W=np.ones(n)
        else: W=np.asarray(fit.steps[k-2].clever)  if fit.steps else np.asarray(fit.hazard_clever)[:,k-2]
        r=m.at_risk(k)&pos; f=m.following(k)&pos
        F=np.bincount((code*L+obs)[f],minlength=(code.max()+1)*L).reshape(-1,L)
        out.append(np.where(r,ow*W*(q*(F[code]==0)).sum(1),0.)); code=code*L+obs
        u,code=np.unique(code,return_inverse=True)
    return np.array(out).T
CAP={}
_o=S.preflight_policy_support
def cap(data,plans,hz,folds): CAP.update(data=data,plans={p.label:p for p in plans}); return _o(data,plans,hz,folds)
def install():
    import cleverly.longitudinal.estimator as E
    S.preflight_policy_support=cap
    if hasattr(E,"preflight_policy_support"): E.preflight_policy_support=cap
class Bump(ClassifierMixin,BaseEstimator):
    """Logistic regression, moved by d in a history (prefix pattern over the last columns) and nowhere else."""
    def __init__(self,d=0.,pats=((0,1),),nb=1): self.d=d; self.pats=pats; self.nb=nb
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=np.inf,max_iter=1000).fit(x,y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x):
        p=self.m.predict_proba(x)[:,1]; x=np.asarray(x)
        for a in self.pats:
            if x.shape[1]==self.nb+len(a): p=p+self.d*(x[:,self.nb:]==np.array(a)).all(1)
        return np.c_[1-p,p]
