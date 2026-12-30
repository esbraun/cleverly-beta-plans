"""Run in each tree with run.ps1. Digest the float bytes, keys and statuses separately."""
from hashlib import sha256
from pathlib import Path
import sys, warnings, traceback
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.estimators.serialize import dumps,loads
from cleverly.interventions import Static, Incremental, Shift, FittedPolicy, LearnedRule, NaturalCourse
from cleverly.longitudinal.blip import BlipProjection
from cleverly.longitudinal.structural import StructuralNestedMean
from tests.unit import test_continuous_longitudinal as panel, test_continuous_survival_functionals as ct
from tests.unit import test_mediation_incremental as med, test_point_tuned_caps as policy
from tests.unit import _learned_rule_support as rules, test_fitted_policy as fitted
warnings.simplefilter("ignore")
def snapshot(fit):
    hashes=[sha256() for _ in range(5)]
    for name,e in fit.estimates.items():
        hashes[0].update(repr((name,e.support.label,e.inference,e.scale)).encode())
        for h,field in zip(hashes[1:],("psi","influence_curve","std_error","ci") if e.supplies_inference else ("psi","influence_curve","plugin_std_error","plugin_interval"),strict=True):
            h.update(np.asarray(getattr(e,field),dtype="<f8").tobytes())
    return (len(fit.estimates), *(h.hexdigest() for h in hashes))
def check(label,run):
    try:
        fit=run()
        if hasattr(fit,"single"): fit=fit.single()
        snap=snapshot(fit)
        print(label,"fit",*snap)
        saved=loads(dumps(fit))
        assert snapshot(saved)==snap
        print(label,"saved",len(saved.estimates))
        est=saved.estimator
        replay=est.refit(saved.data,random_state=est.random_state)
        print(label,"replay",*snapshot(replay))
    except Exception as err:
        print(label,type(err).__name__,str(err)[:160],traceback.extract_tb(err.__traceback__)[-1].name)
rng=np.random.default_rng(3)
n=600
x=rng.normal(size=n); s=rng.integers(0,2,n); a=rng.integers(0,2,n)
y=(x+a+s+rng.normal(size=n)>1).astype(int)
data=pd.DataFrame(dict(y=y,x=x,S=s,a=a,w=1.+s*.2,g=np.arange(n)//3))
cols=dict(outcome="y",treatment="a",covariates=["x","S"])
for cls in (TMLE,AdaptiveIPTW):
    kw=dict(outcome_learner=LogisticRegression()) if cls is TMLE else dict(reduced_outcome_learner=LinearRegression())
    options=dict(treatment_learner=LogisticRegression(),cross_fit=False,random_state=1,simultaneous=False,**kw)
    for tag,extra in [("ordinary",{}),("strata",dict(strata=["S"])),("weighted",dict(weights="w")),("cluster",dict(id="g")),("missing",{}),("joint",dict(id="g",weights="w",strata=["S"]))]:
        frame=data.copy()
        if tag in ("missing","joint"):
            frame.loc[::9,"y"]=np.nan
            frame["d"]=frame.y.notna().astype(int)
            extra["delta"]="d"
        model=cls(interventions=[Static(1,name="a"),Static(0,name="a][S=9")],estimands=("ey_regime","ate_regime"),missingness_learner=LogisticRegression(),**options)
        check(cls.__name__+"-"+tag,lambda:model.fit(frame,**cols,**extra))
    check(cls.__name__+"-arm",lambda:cls(estimands=("ey","ate"),**options).fit(data,**cols))
    if cls is TMLE:
        check("bootstrap",lambda:cls(n_bootstrap=3,estimands=("ate",),**options).fit(data,**cols))
        check("ipsi",lambda:cls(incremental=[Incremental(1.,name="base"),Incremental(2.,name="up vs label")],**options).fit(data,**cols))
for labels in (("up","down"),("up","x|natural mediator")):
    check("med-"+labels[-1],lambda:med.MediationTMLE(functional="incremental",cross_fit=False,random_state=17,
        interventions=tuple(Incremental(d,name=l) for d,l in zip(med.law_module.DELTAS,labels)),
        g_bounds=1e-6,tol=1e-13,**med.oracle_learners("")).fit(med._data("no_z")))
check("med-static",lambda:med.MediationTMLE(cross_fit=False,random_state=17,g_bounds=1e-6,**med.oracle_learners("")).fit(med._data("no_z")))
rng=np.random.default_rng(394)
a,b=rng.integers(0,2,(2,500)); x=rng.normal(size=len(a))
df=pd.DataFrame({"X":x,"A":np.where(a,"b:c","a"),"B":np.where(b,"c","a"),"Y":x+a+3*b+rng.normal(size=len(a)),"g":np.arange(500)//2,"w":1+.1*b})
for cls in (StructuralNestedMean,BlipProjection):
    engine=cls(n_folds=10,learner_folds=2,random_state=17,simultaneous=False,
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        **({"regression_learner":LinearRegression()} if cls==StructuralNestedMean else {"q_bounds":(-10.,14.)}))
    for extra in ({},dict(weights="w"),dict(id="g")):
        check(cls.__name__+str(list(extra)),lambda:engine.fit(df,treatment=("A","B"),outcome="Y",baseline=("X",),**extra))
for tag,params in [("ordinary",{}),("comma",dict(arms=("a","a, b"),cause_names=("c","d"))),("single",dict(causes=False)),("uncut",dict(restricted=(),arms=("a","a, b"),cause_names=("c","b vs a, c")))]:
    check("exact-"+tag,lambda:ct._fit(**params))
check("panel",lambda:panel.ContinuousLongitudinalTMLE([10.,20.],regimens={"a":0,"a, b":1},reference="a",causes={1:"c",2:"d"},cross_fit=False,random_state=0,**panel.COX).fit(panel.simulate_ct(300,1),**panel.CT_COLUMNS))
sample=policy.lawp.sample(1500,11).assign(S=np.arange(1500)%2)
for target in ("fold_average","population","fitted"):
    first=FittedPolicy("tuned",fit=fitted._median_shift,target="fold_average") if target=="fitted" else policy._policies(target)[0]
    for stratified in (False,True):
        args=policy.COLUMNS if not stratified else {**policy.COLUMNS,"covariates":["W","S"],"strata":["S"]}
        check(target+str(stratified),lambda:TMLE(policies=[first,Shift(0.,cap=None,name="tuned [fold 6]")],n_folds=5,**policy._settings()).fit(sample,**args))
for ref in (None,"learned rule"):
    check("learned-"+str(ref),lambda:rules.fit(interventions=[Static(1),NaturalCourse()],reference=ref))
print("Additional runs at five folds, with original data and seeds")
row=Path(__file__).resolve().parents[2]
for probe,refs in [("probes/policies.py",[0]),("review-probes/reads.py",[1,2,3])]:
    code=(row/probe).read_text().replace("n_folds=3","n_folds=5").replace("[fold 4]","[fold 6]")
    for ref in refs:
        sys.argv=[probe,str(ref)]
        exec(compile(code,probe,"exec"),{"__name__":"__main__"})
