"""Synthetic, nonstudy second-path checks. Run in the edited tree."""
import warnings
import numpy as np
from tests.unit.test_level_mean import example,TMLE,LTMLE,Rule,Static,DynamicRegimen,LinearRegression,LogisticRegression,loads,dumps
from cleverly.longitudinal.estimator import _refit_bound
from cleverly.inference.multiplier import band_member
warnings.simplefilter("ignore")
def run(engine,mode):
    f=example()
    f["V"]=f.index%2
    fit={}
    options=dict(random_state=918267,n_bootstrap=3,simultaneous=True,
                 treatment_learner=LogisticRegression(),outcome_learner=LinearRegression())
    if mode=="weights":
        f["H"]=1.+f.V
        fit["weights"]="H"
    if mode=="strata":fit["strata"]="V"
    if mode=="cluster":
        f["G"]=f.index//5
        fit["id"]="G"
    if mode=="missing":
        f["C"]=(f.index%10!=0).astype(int)
        f.loc[f.C==0,"Y"]=np.nan
        if engine=="point":
            fit["delta"]="C"
            options["missingness_learner"]=LogisticRegression()
        else:
            fit["censoring"]=["C"]
            options["censoring_learner"]=LogisticRegression()
    split=mode in ("repeats","folds")
    if mode=="repeats":options.update(repeats=2,simultaneous=False,n_bootstrap=0)
    def decide(h):return (h["W"]>.98).astype(int)
    if engine=="point":
        key="ey_regime[rule]"
        options["outcome_learner"]=LogisticRegression()
        est=TMLE(interventions=[Rule(decide,name="rule",rule_kind="known"),Static(0)],
                 cross_fit=split,n_folds=5,**options)
        r=est.fit(f,outcome="Y",treatment="A",covariates=["W","V"],**fit).single()
    elif engine=="two":
        key="ey_regimen[rule]"
        g=np.random.default_rng(918277)
        f["B"]=f.A
        f["A"]=g.binomial(1,.5,len(f))
        f["L"]=g.binomial(1,.5,len(f))
        if mode=="missing":
            f["D"]=1.
            f.loc[f.C==0,["L","B","D"]]=np.nan
            fit["censoring"]=["C","D"]
        plan=DynamicRegimen("rule",(1,decide),rule_kind="known")
        est=LTMLE({"rule":plan},n_folds=5 if split else 1,**options)
        r=est.fit(f,outcome="Y",treatment=["A","B"],baseline=["W","V"],time_varying=[[],["L"]],**fit)
    else:
        key="ey_regimen[rule]"
        plan=DynamicRegimen("rule",(decide,),rule_kind="known")
        est=LTMLE({"never":0,"rule":plan},n_folds=5 if split else 1,**options)
        r=est.fit(f,outcome="Y",treatment=["A"],baseline=["W","V"],time_varying=[[]],**fit)
    saved=loads(dumps(r))
    e=r[key]
    assert e.to_dict().keys()==saved[key].to_dict().keys()
    assert e.inference==saved[key].inference
    if e.supplies_inference:assert e.ci==saved[key].ci
    assert not band_member(e)
    if mode!="repeats":assert e.bootstrap.diagnostic and e.bootstrap.withheld
    print(engine,mode,'fit',[(k,v.inference,bool(v._level_source)) for k,v in r.estimates.items() if k.startswith(key)],'failed draws',getattr(r.bootstrap,"n_failed",None),flush=True)
    for draw in saved.repeats:
        if engine=="point":
            again,_=saved.estimator.retarget(saved.data,draw.nuisance,estimands=["ey_regime"])
        else:
            again=_refit_bound(saved,draw,(.05,1.)).estimates
        print(' replay',again[key].inference, bool(again[key]._level_source))
        assert bool(e._level_source)==bool(again[key]._level_source)
    assert bool(e._level_source)==(mode not in ("cluster","repeats"))
for engine in ("point","long","two"):
    for mode in ("raw","weights","missing","folds","cluster","repeats","strata"):
        if mode=="strata" and engine!="point":continue
        try:run(engine,mode)
        except Exception as exc:
            import traceback
            print(engine,mode,'ERROR',type(exc).__name__,str(exc)[:140],traceback.extract_tb(exc.__traceback__)[1].line,flush=True)
