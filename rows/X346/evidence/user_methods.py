import sys, warnings, threading; warnings.simplefilter("ignore"); sys.path.insert(0,sys.argv[1])
from dataclasses import dataclass, replace
import numpy as np, pandas as pd, traceback
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.linear_model import *; from sklearn.ensemble import *
from cleverly import *; from cleverly.interventions import *
from cleverly.estimators import TMLE; from cleverly.longitudinal import *
from cleverly.data import CausalData
from cleverly.datasets import make_linear_ate, make_longitudinal, make_shift_dose
from cleverly.study import ExplicitAdjustmentProvider, BackdoorMeanContrast
W=["W1","W2","W3","W4"]; f,_=make_linear_ate(n=600,seed=3)
K=dict(treatment_learner=LogisticRegression(),cross_fit=False,random_state=0)
ps=lambda r:{k:round(float(v.psi),4) for k,v in list(r.estimates.items())[:3]}
def go(t,fn):
    try: print(f"{t:58s}",fn())
    except Exception as e: print(f"{t:58s} ERR {type(e).__name__} {str(e)[:200]}")
D=lambda: PointTreatment(outcome="Y",treatment="A",adjustment=tuple(W))
@dataclass(frozen=True)
class MyMethod(TMLEMethod): pass
class Wrapped:
    """protocol implementation, delegating"""
    def __init__(s,m): s.m=m
    name="tmle"
    def with_overrides(s,**o): return Wrapped(s.m.with_overrides(**o))
    def estimator_kwargs(s,**k): return s.m.estimator_kwargs(**k)
    def __getattr__(s,k):
        if k.startswith("__") or k=="m": raise AttributeError(k)
        return getattr(s.m,k)
def user_method(make):
    def g():
        ol=Ridge(1.); s=CausalStudy(f,design=D()); r=s.identify(ATE()).estimate(make().with_overrides(outcome_learner=ol,**K))
        a=ps(r.estimator.refit(r.data)); sh=r.estimator.outcome_learner is ol; ol.set_params(alpha=1e5); return "shared",sh,a,"->",ps(r.estimator.refit(r.data))
    return g
go("TMLEMethod, learner edited",user_method(TMLEMethod))
go("user subclass of TMLEMethod, learner edited",user_method(MyMethod))
go("user EstimationMethod, learner edited",user_method(lambda:Wrapped(TMLEMethod())))
@dataclass(frozen=True)
class MyFun(BackdoorMeanContrast): pass
class Prov:
    name="mine"
    def __init__(s,sub): s.sub=sub
    def identify(s,study,estimand):
        e=ExplicitAdjustmentProvider().identify(study,estimand)
        if s.sub:
            import dataclasses
            e=replace(e,functional=MyFun(**{x.name:getattr(e.functional,x.name) for x in dataclasses.fields(e.functional)}))
        return replace(e,provider=s)
def prov(sub):
    def g():
        from tests.unit import _learned_rule_support as T
        lr=RandomForestRegressor(10,random_state=0,min_samples_leaf=20); s=CausalStudy(T.law_frame(n=403),design=PointTreatment(outcome="Y",treatment="A",adjustment=T.COVARIATES)); eff=s.identify(LearnedRuleValue(LearnedRule(loss="blip",learner=lr)),provider=Prov(sub))
        r=eff.estimate(outcome_learner=T.outcome_learner(),treatment_learner=T.treatment_learner(),n_folds=5,cv_evaluation=True,simultaneous=False,random_state=0)
        r2=eff.estimate(outcome_learner=T.outcome_learner(),treatment_learner=T.treatment_learner(),n_folds=5,cv_evaluation=True,simultaneous=False,random_state=0)
        return "caller shared",r.estimator.learned_rule.learner is lr,"two results share",r.estimator.learned_rule.learner is r2.estimator.learned_rule.learner,"est is effect's",r.estimator.learned_rule.learner is r.identified_effect.functional.interventions[0].learner
    return g
go("custom provider",prov(False)); go("custom provider, own functional class",prov(True))
L,_=make_longitudinal(n=500,seed=12)
Ld=LongitudinalTreatment(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
lk=lambda **k: dict(outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),random_state=5,n_folds=2,simultaneous=False)|k
c=dict(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
def ser(kind):
    def g():
        mk={"pd":lambda v:pd.Series(v),"list":list}[kind]
        rg={"always":mk([1,1]),"never":mk([0,0])}; r=LTMLE(rg,**lk()).fit(L,**c); a=ps(r.estimator.refit(r.data))
        if kind=="pd": rg["always"].iloc[1]=0
        else: rg["always"][1]=0
        return a,"->",ps(r.estimator.refit(r.data))
    return g
go("regimen as pandas Series edited, refit",ser("pd"))
def ipsi():
    s=CausalStudy(L,design=Ld); from cleverly import IPSIMethod
    import cleverly.study as cs
    from cleverly.longitudinal import IPSI
    from cleverly import IncrementalEffect
    e=s.identify(IncrementalEffect([Incremental(2.),Incremental(.5)])); r=e.estimate("ipsi",outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),random_state=5,n_folds=2,simultaneous=False)
    return "estimator learner is method's", r.estimator.outcome_learner is r.method.models.outcome_learner
go("IPSI on the study route",ipsi)
def lt():
    r=CausalStudy(L,design=Ld).identify(RegimeMean({"a":[1,1]})).estimate(**lk()); return "estimator learner is method's", r.estimator.outcome_learner is r.method.models.outcome_learner
go("LTMLE on the study route",lt)
# writes by a user function
def pol(kind,frame):
    def g():
        d,_=make_shift_dose(n=300,seed=7)
        from cleverly.interventions import ModifiedPolicy
        import inspect
        def m(a,w):
            if kind=="dose": a+=.5; return a
            if kind=="wloc": w.loc[w.W1>0,"W1"]=0.; return a+.5
            if kind=="wnew": w["g"]=1.; return a+.5
        if frame=="arrays": dat=CausalData.from_arrays(outcome=d.Y.to_numpy().copy(),treatment=d.A.to_numpy().copy(),covariates=d[["W1","W2","W3"]].to_numpy().copy(),covariate_names=["W1","W2","W3"],treatment_kind="continuous")
        P=ModifiedPolicy(m, inverse=lambda a,w:a-.5, inverse_derivative=lambda a,w:np.ones(len(a)),name="u") 
        e=TMLE(estimands=("ey_policy",),policies=[P],outcome_learner=LinearRegression(),**K)
        r=(e.fit(dat) if frame=="arrays" else e.fit(d,outcome="Y",treatment="A",covariates=["W1","W2","W3"],treatment_kind="continuous")).single(); return ps(r)
    return g
print(__import__("inspect").signature(ModifiedPolicy))
for k in("dose","wloc","wnew"):
    for fr in("frame","arrays"): go(f"policy writes {k}, {fr}",pol(k,fr))
def reg(kind,frame):
    def g():
        def rule(w):
            if kind=="loc": w.loc[w.W1>0,"W1"]=0.; return (w.W1>=0).astype(int)
            w["g"]=1; return (w.W1>0).astype(int)
        from cleverly.interventions import Dynamic
        a={}
        dat=f if frame=="frame" else CausalData.from_arrays(outcome=f.Y.to_numpy().copy(),treatment=f.A.to_numpy().copy(),covariates=f[W].to_numpy().copy(),covariate_names=W)
        kw=dict(outcome="Y",treatment="A",covariates=W) if frame=="frame" else {}
        return ps(TMLE(estimands=("ey_regime",),interventions=[Dynamic(rule,name="d")],outcome_learner=LinearRegression(),**K).fit(dat,**kw).single())
    return g
for k in("loc","new"):
    for fr in("frame","arrays"): go(f"rule writes {k}, {fr}",reg(k,fr))
