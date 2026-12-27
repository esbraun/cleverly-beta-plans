import sys, warnings, copy, pickle; warnings.simplefilter("ignore"); sys.path.insert(0,sys.argv[1])
import numpy as np, pandas as pd
from sklearn.linear_model import *; from sklearn.ensemble import *
from cleverly import *; from cleverly.interventions import *
from cleverly.estimators import TMLE; from cleverly.longitudinal import *
from cleverly.data import CausalData
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from cleverly.survival.data import ContinuousSurvivalData
from cleverly.datasets import make_linear_ate, make_longitudinal, make_shift_dose
import tests.unit._capability_sweep_support as S
W=["W1","W2","W3","W4"]; f,_=make_linear_ate(n=600,seed=3)
K=dict(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0)
def go(tag,fn):
    try: a,b=fn(); print(f"{tag:62s} {'MOVED' if str(a)!=str(b) else 'same '} {str(a)[:80]} -> {str(b)[:80]}")
    except Exception as e: print(f"{tag:62s} ERR {type(e).__name__} {str(e)[:200]}")
def ps(r): return {k:round(float(v.psi),4) for k,v in list(r.estimates.items())[:3]}
def cox_data():
    cx=[CoxHazard("main")]; d=ContinuousSurvivalData.from_frame(S._continuous_frame(),time="time",event="event",treatment="A",baseline=["W"])
    e=ContinuousSurvivalTMLE(horizons=(.5,1.),hazard_library=tuple(cx),censoring_library=(CoxHazard("main"),),cross_fit=False,random_state=0)
    r=e.fit_data(d); shared=r.estimator.hazard_library[0] is cx[0]; a=ps(r.estimator.refit(r.data,random_state=0))
    for k in vars(cx[0]):
        if vars(cx[0])[k]=="main": setattr(cx[0],k,"treatment")
    print("   shared learner after fit_data:",shared, vars(cx[0]))
    return a, ps(r.estimator.refit(r.data,random_state=0))
go("exact times: fit_data, hazard learner edited, refit",cox_data)
def prepared():
    d=CausalData.from_frame(f,outcome="Y",treatment="A",covariates=W); r=TMLE(estimands=("ate",),**K).fit(d).single(); a=ps(r.estimator.refit(r.data)); d.outcome[:300]=0.; return a,ps(r.estimator.refit(r.data))
go("prepared CausalData edited after the fit",prepared)
def known(kind):
    def g():
        p=np.column_stack([np.full(600,.5)]*2)+np.random.default_rng(0).uniform(-.1,.1,(600,1))*[[1,-1]]
        arg={"arr":p,"dict":{0:p[:,0].copy(),1:p[:,1].copy()}}[kind]
        if kind=="dict": pass
        e=TMLE(estimands=("ate",),**{**K,"treatment_learner":None}); r=e.fit(f,outcome="Y",treatment="A",covariates=W,treatment_probabilities=arg).single(); a=ps(r.estimator.refit(r.data))
        if kind=="arr": p[:]=p[::-1]
        else: arg[1][:]=.9; arg[0][:]=.1
        return a,ps(r.estimator.refit(r.data))
    return g
go("known probabilities, array form edited",known("arr")); go("known probabilities, dict of arrays edited",known("dict"))
# regimens in the study route
L,_=make_longitudinal(n=500,seed=12)
def design(): return LongitudinalTreatment(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
def lk(): return dict(outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),random_state=5,n_folds=2,simultaneous=False)
def regs(what):
    def g():
        rg={"always":[1,1],"never":[0,0]}; s=CausalStudy(L,design=design()); eff=s.identify(RegimeMean(rg)); r=eff.estimate(**lk())
        rep=lambda:{"second":ps(eff.estimate(**lk())),"summary":r.summary().__str__(),"refit":ps(r.estimator.refit(r.data)),"full":str(r.summary(detail="full")),"plas":str(eff.functional.interventions)}[what]
        a=rep()
        if what.startswith("x"): pass
        rg["always"][:]=[1,0]; rg["never"]=[0,1]
        return a,rep()
    return g
for w in ("second","refit","summary","full","plas"): go(f"study regimens dict and lists edited: {w}",regs(w))
def arrreg():
    rg={"always":np.array([1,1]),"never":np.array([0,0])}; r=LTMLE(rg,**lk()).fit(L,outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"]); a=ps(r.estimator.refit(r.data)); rg["always"][:]=[1,0]; return a,ps(r.estimator.refit(r.data))
go("LTMLE regimens as arrays edited: refit",arrreg)
def pol(what):
    def g():
        d,_=make_shift_dose(n=300,seed=7); P=[Shift(.5,cap=None,name="up")]
        s=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W1","W2","W3"),treatment_kind="continuous")); eff=s.identify(ModifiedTreatmentPolicy(P)); kk=dict(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0,simultaneous=False)
        r=eff.estimate(**kk); rep=lambda:{"second":ps(eff.estimate(**kk)),"summary":str(r.summary(detail="full")),"refit":ps(r.estimator.refit(r.data))}[what]; a=rep(); P[0]=Shift(1.5,cap=None,name="up"); return a,rep()
    return g
for w in ("second","summary","refit"): go(f"study policies list edited: {w}",pol(w))
def rule(what):
    def g():
        from tests.unit import _learned_rule_support as T
        lr=RandomForestRegressor(10,random_state=0,min_samples_leaf=20); s=CausalStudy(T.law_frame(n=403),design=PointTreatment(outcome="Y",treatment="A",adjustment=T.COVARIATES)); eff=s.identify(LearnedRuleValue(LearnedRule(loss="blip",learner=lr)))
        kk=dict(outcome_learner=T.outcome_learner(),treatment_learner=T.treatment_learner(),n_folds=5,cv_evaluation=True,simultaneous=False,random_state=0); r=eff.estimate(**kk)
        rep=lambda:{"second":ps(eff.estimate(**kk)),"refit":ps(r.estimator.refit(r.data)),"summary":str(r.summary(detail="full")),"identified":str(r.identified_effect.estimand)}[what]; a=rep(); lr.set_params(max_depth=1,min_samples_leaf=100); return a,rep()
    return g
for w in ("second","refit","summary","identified"): go(f"learned rule learner edited, study route: {w}",rule(w))
def deflt():
    import cleverly.methods as M
    ol=Ridge(1.); m=TMLEMethod(); m=m.with_overrides(outcome_learner=ol,treatment_learner=LogisticRegression(),cross_fit=False,random_state=0) ; s=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(W))); r=s.identify(ATE()).estimate(m); a=ps(r.estimator.refit(r.data)),str(r.method); ol.set_params(alpha=1e5); return a,(ps(r.estimator.refit(r.data)),str(r.method))
go("study, method object's learner edited",deflt)
def numpybacked():
    arr=f[W+["A","Y"]].to_numpy(float).copy(); arr=np.column_stack([arr,arr[:,0]*2]); d=pd.DataFrame(arr,columns=W+["A","Y","sc"],copy=False); s=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(W)))
    q=lambda: float(np.sum(np.asarray(s._source["sc"]))) if s._source is not None else None
    a=q(); d.loc[d.A==1,"sc"]=99.; b=q(); arr[:,6]=5.; return a,(b,q())
go("study's unused columns (_source, external score) after .loc, array",numpybacked)
def score():
    d=f.copy(); d["sc"]=d.W1*.5; s=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(W))); e=s.identify(ATE()); q=lambda: str(e.assess_score("sc",computed_from=["W1"],score_kind="external",**K).estimates) if False else round(float(np.sum(e._external_score("sc",["W1"],"external"))),3); a=q(); d.loc[d.A==1,"sc"]=99.; return a,q()
go("external score after .loc",score)
for be in ("polars","pyarrow"):
    def g():
        mod=__import__(be); arrs={c:f[c].to_numpy(float).copy() for c in W+["A","Y"]}
        d=mod.DataFrame(arrs) if be=="polars" else mod.table(arrs)
        s=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(W))); a=ps(s.identify(ATE()).estimate(**K))
        for c in ("Y","A"): arrs[c][:]=arrs[c][::-1]
        return a,ps(s.identify(ATE()).estimate(**K))
    go(f"{be} frame over numpy arrays, arrays edited",g)
def des(what):
    def g():
        o=["Y"];tv=[[],["L2"]];tr=["A1","A2"]; dd=LongitudinalTreatment(outcome="Y",treatment=tr,baseline=["W1","W2"],time_varying=tv,censoring=["C1","C2"]); s=CausalStudy(L,design=dd); a=str(s.summary()),str(s.design); tr[0]="ZZ"; tv[1].append("QQ"); return a,(str(s.summary()),str(s.design))
    return g
go("design's lists edited: study summary",des("s"))
