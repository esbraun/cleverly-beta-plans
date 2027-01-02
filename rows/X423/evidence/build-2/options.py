"""Positive-mask fits and persisted replays. Separate unsupported combinations."""
import warnings
from routes import loads,dumps,hz,hm,np,TMLE
from tests.unit import test_projection_basis as p
from cleverly.exceptions import CapabilityError
warnings.simplefilter("ignore")
def point(route,rule,alg,model):
    d,cols,opt=p.varied("weights" if route=="repeats" else route)
    if "wt" not in d:
        d=d.assign(wt=np.where(np.arange(len(d))%7,1.,0.))
        cols["weights"]="wt"
    if route=="repeats":opt.update(repeats=2)
    if route in ("weights","repeats","clusters"):opt.update(targeting_scheme="fold")
    if alg=="iterative":opt.update(step_bound=.02)
    result=p.fit(d,columns=cols,**p.axis(model),targeting=alg,step_size=.02,stopping=rule,**opt)
    loaded=loads(dumps(result))
    for k,e in result.estimates.items():
        np.testing.assert_array_equal(loaded.estimates[k].influence_curve,e.influence_curve)
        assert loaded.estimates[k].psi==e.psi
    if route=="repeats":
        assert len(loaded.repeats)==2
        for split in loaded.repeats:
            est,fl=loaded.estimator.retarget(loaded.data,split.nuisance,estimands=tuple(loaded.config.estimands))
            assert all(est[k].psi==v.psi for k,v in split.estimates.items())
    else:
        est,fl=loaded.estimator.retarget(loaded.data,loaded.nuisance,estimands=tuple(loaded.config.estimands))
        for k,v in result.estimates.items():
            np.testing.assert_allclose(est[k].psi,v.psi,rtol=1e-10,atol=1e-12)
    assert all(x.stopping==rule for x in fl.values())
def hazard(route,rule,alg,model):
    d=hz.LAW.frame()
    i=np.arange(len(d))
    cols=dict(weights="wt")
    opt={}
    d=d.assign(wt=np.where(i%13,1.+(i%3 if route=="weights" else 0),0.))
    if route=="clusters":
        d=d.assign(cid=i//3)
        cols.update(id="cid")
    if route=="repeats":opt.update(repeats=2)
    if route=="strata":cols.update(strata=["W"])
    if model:opt.update(msm=hm._msm())
    f=hz.LTMLE(hz.REGIMENS,n_folds=5 if route=="repeats" else 1,random_state=1,survival_model="hazard",stopping=rule,targeting=alg,step_size=.02,outcome_learner=hm.Additive() if model else hz.ArmOnly(),treatment_learner=hz.CellProbabilities(),censoring_learner=hz.CellMeans(),**opt).fit(d,**cols,**hz.LAW.fit_columns())
    loaded=loads(dumps(f))
    for draw in loaded.repeats:
        replay=hm._refit_bound(loaded,draw,loaded.config.g_bounds)
        assert hm._fitted_replay_matches(loaded,draw,replay)
for rule in ("scaled_var","sample_size"):
    for cls,args in [(TMLE,()),(hz.LTMLE,(hz.REGIMENS,))]:
        try:cls(*args,n_bootstrap=4,stopping=rule)
        except CapabilityError as e: print(cls.__name__,rule,"bootstrap refusal",str(e)[:90])
        else:raise AssertionError("bootstrap")
    for route in ["weights","clusters","missing","strata","repeats"]:
        for alg in ("one_step","iterative"):
            for model in ("identity","difference"):
                point(route,rule,alg,model)
                print("point",route,rule,alg,model,"OK")
            if route!="missing":
                for model in ([False,True] if alg=="one_step" else [False]):
                    try:hazard(route,rule,alg,model)
                    except TypeError as e:
                        assert route=="strata" and "strata" in str(e)
                        print("hazard",route,rule,alg,model,"refused")
                    else:print("hazard",route,rule,alg,model,"OK")
