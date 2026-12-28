import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.linear_model import Ridge, LogisticRegression, LinearRegression
from sklearn.frozen import FrozenEstimator
from cleverly import *
import tests.unit.test_settings_ownership as S
from tests.unit.test_settings_ownership import _point_fit,_refitted,_numbers,_panel_settings,_survival_data,_survival_estimator,FRAME,W,NODES,PANEL,POINT
def t(name,f):
    try: print(name,'->',f(),flush=True)
    except BaseException as e: print(name,'!!',type(e).__name__,str(e)[:300],flush=True)
X=np.column_stack([FRAME["A"],FRAME[list(W)]])
class ByName(RegressorMixin,BaseEstimator):
    """average of a dict of learners"""
    def __init__(self,members=None): self.members=members
    def fit(self,X,y,sample_weight=None):
        self.fitted_={k:clone(v).fit(X,y) for k,v in self.members.items()}; return self
    def predict(self,X): return np.mean([m.predict(X) for m in self.fitted_.values()],0)
def dictfrozen():
    m=LinearRegression().fit(X,FRAME.Y)
    e,r=_point_fit(outcome_learner=ByName({'prior':FrozenEstimator(m),'ridge':Ridge()}))
    b=_refitted(r); m.fit(X[:60],2*FRAME.Y[:60]); return _numbers(r),b,_refitted(r)
t('dict of learners, one frozen',dictfrozen)
class Prefit(RegressorMixin,BaseEstimator):
    def __init__(self,model=None): self.model=model
    def __sklearn_clone__(self): return self
    def fit(self,X,y,sample_weight=None): return self
    def predict(self,X): return self.model.predict(X)
def pre():
    m=LinearRegression().fit(X,FRAME.Y)
    e,r=_point_fit(outcome_learner=Prefit(m))
    b=_refitted(r); m.fit(X[:60],2*FRAME.Y[:60]); return b,_refitted(r)
t('__sklearn_clone__ self',pre)
def objlib():
    from cleverly.survival.cox import CoxHazard
    l=CoxHazard("main"); a=np.empty(1,object); a[0]=l
    r=_survival_estimator(a).fit_data(_survival_data()); b=_refitted(r); l.terms="treatment"
    return b==_refitted(r), type(r.estimator.hazard_library)
t('object array hazard library',objlib)
def reg(mk,ed):
    al=mk([1,1]); regs={"always":al,"never":mk([0,0])}
    eff=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES)).identify(RegimeMean(regs))
    f=eff.estimate(**_panel_settings()); b=_numbers(f); ed(al)
    s=_numbers(eff.estimate(**_panel_settings())); g=_refitted(f)
    return b,s,g
def e1(a): a[1]=0
t('pd.array regimen',lambda: reg(pd.array,e1))
t('object array regimen',lambda: reg(lambda v: np.array(v,dtype=object),e1))
import collections
t('UserList regimen',lambda: reg(collections.UserList,e1))
import array
t('array.array regimen',lambda: reg(lambda v: array.array('l',v),e1))
def objdyn():
    inner=[np.array([1.0]*len(PANEL)),np.array([1.0]*len(PANEL))]
    a=np.empty(2,object); a[0],a[1]=inner
    regs={"always":a,"never":[0,0]}
    eff=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES)).identify(RegimeMean(regs))
    f=eff.estimate(**_panel_settings()); b=_numbers(f); inner[1][:]=0
    return b,_numbers(eff.estimate(**_panel_settings()))
t('object array of arrays',objdyn)
def dup(): # cyclic tuple etc
    class T2(tuple):
        def __new__(cls,a,b): return super().__new__(cls,(a,b))
    return reg(lambda v:T2(np.int8(v[0]),np.int8(v[1])),lambda a:None)[0]
t('tuple subclass regimen',dup)
def proto():
    el=["adults"]
    kw=dict(target_population="x",eligibility=el,time_zero="t",treatment_strategies=["a"],treatment_versions=["v"],outcome="o",horizon="h",intercurrent_event_handling=["i"],interference_unit="u",assumption_rationale=["r"])
    p=StudyProtocol(**kw); el.append("z"); return p.eligibility
t('protocol',proto)
def seedlearner():
    # refit on doc example
    e,r=_point_fit(); r.estimator.outcome_learner=LinearRegression(); return _numbers(r.estimator.refit(r.data)),_numbers(r)
t('doc example',seedlearner)
# subclass calling super().fit twice and keeping both
from cleverly.estimators import TMLE
class Two(TMLE):
    def fit(self,*a,**k):
        r1=super().fit(*a,**k); r2=super().fit(*a,**k); self.kept=(r1,r2); return r2
def two():
    est=Two(estimands=("ate",),**S._point_settings()); r=est.fit(FRAME,**S.ROLES)
    a,b=est.kept; return a.single().estimator.outcome_learner is b.single().estimator.outcome_learner, a.single().estimator.outcome_learner is est.outcome_learner
t('super fit twice',two)
class TwoIn(TMLE):
    """overrides a hook that runs inside the fit and keeps an auxiliary fit"""
    def _fit_prepared(self,p):
        if not getattr(self,'_b',False):
            self._b=True
            self.aux=super().fit(FRAME,**S.ROLES)
        return super()._fit_prepared(p)
def twoin():
    est=TwoIn(estimands=("ate",),**S._point_settings()); r=est.fit(FRAME,**S.ROLES).single()
    x=r.estimator.aux.single(); return x.estimator is r.estimator
t('aux fit in hook',twoin)
# exception leaves ctxvars
from cleverly.learners import _settled as Z
class Boom(Ridge):
    def fit(self,*a,**k): raise RuntimeError('boom')
t('boom',lambda:_point_fit(outcome_learner=Boom()))
print(Z._HELD.get(),Z._RUNNING.get())
