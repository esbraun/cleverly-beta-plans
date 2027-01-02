import sys,warnings,traceback
from unittest.mock import patch
import numpy as np
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import loads,dumps
from cleverly.interventions import Static,Rule,Stochastic
from cleverly.inference import _hidden as h
from tests.unit.test_policy_ratio_interval import _mar_data,_lr,_ix
from tests.unit.test_attributable_mar_stack import _frame
warnings.simplefilter("ignore")
def equal(a,b):
    np.testing.assert_allclose(a,b,atol=1e-11,rtol=1e-11)
def rule(data):return (data["W"]>0).astype(float)
def coin(data):return np.full((len(data["W"]),2),.5)
def run(case):
    d=_mar_data()
    d["Z"]=np.arange(len(d))//4
    d["S"]=np.arange(len(d))%2
    d["weight"]=np.where(np.arange(len(d))%13,1.,0.)
    d["known"]=np.where(np.arange(len(d))%19,1,0)
    args=dict(outcome="Y",treatment="A",delta="R",covariates=["W"])
    names=("ey0","ey1","ate","rr","or","ey_obs")
    opts={}
    if case=="shuffle": d=d.iloc[::-1].reset_index(drop=True)
    if case=="strata":args.update(strata="S",covariates=["W","S"])
    if case=="cluster":args["id"]="Z"
    if case in ("weight","scale"):
        args["weights"]="weight"
        if case=="scale": d["weight"]*=37
    if case=="missingA":
        d["A"]=d.A.where(d.known==1)
        args["treatment_delta"]="known"
        names=names[:-1]
    if case=="regime":
        opts["interventions"]=[Static(0),Rule(rule,name="known",rule_kind="known"),Stochastic(coin,name="coin",density_kind="known")]
        names=("ey_regime","ate_regime")
    if case=="multi":
        d=_frame(arms=3,n=1200)
        args.update(covariates=["W1","W2"],delta="Delta")
        names=("ey","ate","rr","or")
    if case in ("stack","fold","repeat","calibrated"):
        opts.update(cross_fit=True,n_folds=5,repeats=3 if case=="repeat" else 1,cv_evaluation=case=="fold",calibrate_propensity=case=="calibrated")
        if case=="fold": names=names[:3]
        if case=="calibrated": names=names[:-1]
    if case=="bands":opts["simultaneous"]=True
    if case=="boot":opts["n_bootstrap"]=3
    settings=dict(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),cross_fit=False,simultaneous=False,random_state=71,estimands=names)
    model=TMLE(**(settings|opts))
    def fit(): return model.fit(d,**args).single()
    f=fit()
    saved=loads(dumps(f))
    for name,e in f.estimates.items():
        equal([e.psi,e._added,e.variance],[saved[name].psi,saved[name]._added,saved[name].variance])
        if e.supplies_inference:equal(e.ci,saved[name].ci)
    count=0
    for split in f.repeats:
        replay,_=model.retarget(f.data,split.nuisance,estimands=f.config.estimands)
        for name,e in split.estimates.items():
            if name.startswith("ey_obs"):continue
            assert e._mar is not None,name
            count+=1
            equal(e._mar.gross,replay[name]._mar.gross)
            assert e._added>=e._before_mar
    assert count
    levels=[k for k,v in f.estimates.items() if v.scale=="level" and not k.startswith("ey_obs")]
    if case!="strata":
        for top,bottom in [(levels[1],levels[0])]+([(levels[0],"ey_obs")] if "ey_obs" in f.estimates else []):
            for kind in ("rr","or"):
                e=f.ratio(top,bottom,kind=kind)
                r=saved.ratio(top,bottom,kind=kind)
                equal([e.psi,e.variance,e._added],[r.psi,r.variance,r._added])
                if len(f.repeats)==1:assert e._mar is not None
        e=f.contrast(lambda v:v[0]-v[1],levels[:2],gradient=lambda v:np.array([1.,-1.]))
        if len(f.repeats)==1:assert e._mar is not None
    with patch.object(h,"_mar_mode",return_value="off"):
        old=fit()
        draws=model._bootstrap_point_estimates(f.data,None,f.config.estimands)
    new=model._bootstrap_point_estimates(f.data,None,f.config.estimands)
    for k,e in f.estimates.items():
        assert (e.psi,e.inference,e.support.label)==(old[k].psi,old[k].inference,old[k].support.label)
        if e.supplies_inference:
            assert e.ci[0]<=old[k].ci[0]+1e-11 and e.ci[1]>=old[k].ci[1]-1e-11,k
        equal(draws[k],new[k])
    print(case,"PASS",count,[(k,round(v._added,9)) for k,v in f.estimates.items()][:6],flush=True)
if __name__=="__main__":
    for case in sys.argv[1:] or "plain shuffle weight scale cluster strata multi regime missingA stack fold calibrated repeat boot bands".split():
        try:run(case)
        except Exception as exc:
            print(case,"FAILED",str(exc)[:180],flush=True)
            traceback.print_exc()
