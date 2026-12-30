"""Exercise fitted and second paths, staying inside each option's supported domain."""
from pathlib import Path
import warnings,sys,traceback
import numpy as np, pandas as pd
import cleverly
from cleverly.inference import interval_reference
from cleverly.inference.multiplier import simultaneous_bands
from cleverly.longitudinal.estimator import _refit_bound,_exact_replay_equal
from cleverly.estimators.serialize import dumps,loads
from tests.unit.test_ipsi_e2e import IPSI,TILTS,LONGITUDINAL_NODES,longitudinal_learners,make_longitudinal
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Rule,Static
warnings.simplefilter("ignore")
assert Path(cleverly.__file__).resolve()==Path.cwd()/"src/cleverly/__init__.py"
print(Path.cwd().name,"src/cleverly/__init__.py")
def line(label,e):
    print(label,e.name,"psi",e.psi,"V",e.variance,"T",e._hidden,"applied",e._added,"flag",bool(e._flag),e.support.label)
    if e.supplies_inference:
        assert interval_reference(e,level=.99).std_error==e.std_error
        print("99%",interval_reference(e,level=.99).lower,interval_reference(e,level=.99).upper)
        assert "_hidden" not in e.to_dict()
    else:assert not e._flag and not e._added
def check(label,r):
    loaded=loads(dumps(r))
    print(label,"saved",len(r.estimates))
    assert all(_exact_replay_equal(e,loaded[k]) for k,e in r.estimates.items())
    for b in [r.simultaneous,getattr(r,"bootstrap_band",None)]:
        if b is not None:
            print("band",len(b.bands),b.critical_value,b.support.label)
            for k in b.bands:
                assert not r[k]._flag or r[k]._flag in b.support.reason
    print("summary",len(str(r.summary())))
    return loaded
def longitudinal(option,n):
    d,_=make_longitudinal(n=n,seed=0)
    print("missing",d.Y.isna().sum())
    args=LONGITUDINAL_NODES.copy()
    if option=="weights":
        d["weight"]=1.+(d.W1>0)
        args["weights"]="weight"
    if option=="cluster":
        d["unit"]=np.arange(n)//2
        args["id"]="unit"
    model=IPSI(TILTS,**longitudinal_learners(n_bootstrap=24,simultaneous=True))
    r=model.fit(d,outcome="Y",**args)
    key="ate_regimen[odds x2 vs natural course]"
    e=r[key]
    line(option,e)
    loaded=check(option,r)
    fast=model._bootstrap_estimates(r.data)
    print("fast",fast[key])
    assert np.allclose(fast[key],(e.psi,np.sqrt(e.variance)))
    for b in [r.config.g_bounds,(.05,1.)]:
        x=_refit_bound(loaded,loaded.repeats[0],b).estimates[key]
        line(str(b),x)
        if b==r.config.g_bounds:assert (x.support,x._added,x._hidden)==(e.support,e._added,e._hidden)
def point():
    rng=np.random.default_rng(334)
    n=4000
    d=pd.DataFrame(dict(A=rng.binomial(1,.5,n),W=rng.normal(size=n),S=(np.arange(n)%20==0).astype(int),Y=rng.binomial(1,.4,n)))
    model=TMLE(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),estimands=("ey","ate"),cross_fit=False,simultaneous=True,n_bootstrap=24,random_state=0)
    r=model.fit(d,outcome="Y",treatment="A",covariates=["W","S"],strata="S").single()
    loaded=check("strata",r)
    key="ey[1][S=1]"
    line("stratum contrast",loaded.contrast(lambda p:p[0]-p[1],[key,"ey[1]"]))
    print("fast",model._bootstrap_point_estimates(r.data,None,r.config.estimands)[key])
    replay,_=model.retarget(r.data,r.nuisance,estimands=r.config.estimands,g_bounds=(.05,.95))
    print("retarget",replay[key].psi)
def policy():
    sys.path.insert(0,str(Path(__file__).parent.parent))
    import flag_probe
    cell="mtp/pricing_ltmle_tau5/option"
    draw,fit=flag_probe.cells()[cell]
    for rep in range(6):
        d,_=draw(int(np.random.SeedSequence([3340016,sum(map(ord,cell)),rep]).generate_state(1)[0]))
        r=fit(d)
        e=next(x for x in r.estimates.values() if x.components)
        line("policy_weighted",e)
        print("curve V",e.policy.influence_variance,"curve SE",np.sqrt(e.policy.influence_variance),"to_dict curve SE",e.to_dict().get("influence_curve_std_err"))
        if e._flag:
            loaded=check("policy",r)
            for b in (r.config.g_bounds,(.05,1.)):
                x=_refit_bound(loaded,loaded.repeats[0],b).estimates[e.name]
                line(str(b),x)
            return
if __name__=="__main__":
    for case in sys.argv[1:] or ["missing","weights","cluster","large","point","policy"]:
        try:
            if case=="policy":policy()
            elif case=="point":point()
            else:longitudinal(case,800 if case=="large" else 400)
        except Exception:traceback.print_exc()
