"""Tilt cases for the corrected U. Every number: U, U of the plan (rev 6), real move per unit of error."""
import importlib.util, proto3 as z; from late import *
sp=importlib.util.spec_from_file_location("old","/home/user/cleverly-beta-plans/rows/X355/probes/proto3.py"); old=importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
from cleverly.longitudinal import sequential as S
from cleverly.longitudinal import IPSI
from cleverly.interventions import Incremental
from sklearn.dummy import DummyClassifier
from sklearn.base import BaseEstimator,ClassifierMixin
class B(ClassifierMixin,BaseEstimator):
    """main effects logistic, moved by e[(a1,a2)] at that history (last two columns), optionally only where the first column is w"""
    def __init__(self,e=(),w=None): self.e=e; self.w=w
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=1e6,max_iter=2000).fit(x,y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x):
        x=np.asarray(x); p=self.m.predict_proba(x)[:,1]
        for a1,a2,s,l in self.e: p=p+s*((x[:,1]==a1)&(self.col(x)==a2)&((x[:,0]==self.w) if self.w is not None else True))
        return np.c_[1-p,p]
    def col(self,x): return x[:,2] if x.shape[1]==3 else np.where(x[:,2]==1,1,np.where(x[:,-1]==1,2,0))
def run(d,plan,e=(),w=None,tl=None,n_folds=1,**kw):
    r=IPSI({"q":plan},outcome_learner=B(tuple(e),w),pseudo_learner=LinearRegression(),treatment_learner=tl or lr(),n_folds=n_folds,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]],**kw)
    f=next(iter(r.fits.values())); return r,f,next(iter(r.estimates.values()))
def moves(d,plan,emp,eps=.02,**kw):
    """U new, U old, and the largest move over the signs: sum over levels of |move| one at a time"""
    r,f,e=run(d,plan,**kw); c=z.cells_steps(z.CAP["data"],z.CAP["plans"]["q"],f); U=z.shift(c,z.CAP["data"].weights)
    old.CAP.update(z.CAP); Uo=old.by_steps(z.CAP["data"],z.CAP["plans"]["q"],f).sum(1).mean()
    m=[(run(d,plan,e=[(a1,a2,eps,0)],**kw)[2].psi-e.psi)/eps for a1,a2 in emp]
    p=f.psi_scaled; se=e.plugin_std_error; k=(p*(1-p))**.5/se
    return dict(U=U,rev6=Uo,move=np.abs(m).sum(),signed=np.round(m,4),B=U*k,Brev6=Uo*k,Bmove=np.abs(m).sum()*k,inf=e.inference,n=len(d))
def show(nm,o): print(f"{nm:52s} U {o['U']:.5f} rev6 {o['rev6']:.5f} move {o['move']:.5f} {o['signed']} B {o['B']:.3f} rev6 {o['Brev6']:.3f} move {o['Bmove']:.3f} {o['inf']}",flush=True)
