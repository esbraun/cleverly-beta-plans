"""Run with probes on PYTHONPATH. Each solve checked against BASE by local.py."""
from local import monitor,calls,it,patch,np,warnings
from count import settings,fit
from tests.unit import test_projection_basis as t
from cleverly.estimators.serialize import dumps, loads
from cleverly.exceptions import CleverlyError
from cleverly.plotting import forest
import traceback
from types import SimpleNamespace
def same(r,s):
    for k,e in r.estimates.items():
        a=s.estimates[k]
        assert (e.psi,e.plugin_std_error,e.inference,e.support.label)==(a.psi,a.plugin_std_error,a.inference,a.support.label)
        if e.supplies_inference:
            assert e.ci==a.ci
        np.testing.assert_equal(e.influence_curve,a.influence_curve)

def run(label,fn):
    calls.clear()
    try:
        with monitor(),warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fn()
        print("PASS",label,len(calls),"changed",sum(k!=old for n,k,m,f,old in calls),"failures",sum(f is not None for n,k,m,f,old in calls))
    except CleverlyError as e:
        print("REFUSAL",label,type(e).__name__,str(e)[:165])
    except Exception:
        print("ERROR",label)
        traceback.print_exc(limit=5)

def follow(r):
    saved=loads(dumps(r))
    same(r,saved)
    if len(r.repeats)==1:
        estimates,fl=saved.estimator.retarget(saved.data,saved.repeats[0].nuisance,
            estimands=saved.config.estimands,conditions=saved.config.support_conditions)
        for k,e in r.estimates.items():
            a=estimates[k]
            if e.inference!=a.inference:
                print("retarget status",k,e.inference,a.inference)
                assert (e.inference,a.inference)==("sparse_arm_plugin","influence_curve")
                assert (a.psi,a.plugin_std_error,a.support.label)==(e.psi,e.plugin_std_error,e.support.label)
                np.testing.assert_equal(e.influence_curve,a.influence_curve)
            else:
                same(SimpleNamespace(estimates={k:e}),SimpleNamespace(estimates=estimates))
    curve=saved.diagnostics.truncation_curve([.01,.05])
    assert np.isfinite(curve["psi"]).all()

def attack(label,**kw):
    rule=kw.pop("rule","scaled_var")
    args=settings(2,"external")|kw
    b,r,w=fit(837409102,rule,"best",**args)
    g,s,z=fit(837409102,rule,"last",**args)
    print(label,b.n_iter,b.best_iterate,b.failure,b.rule_ratio,[a.category.__name__ for a in w])
    if b.folds:
        assert b.best_iterate is None
        for a,c in zip(b.folds,g.folds,strict=True):
            np.testing.assert_equal(a.index,c.index)
            print("fold",a.n_iter,a.best_iterate,a.converged,c.converged)
    elif b.converged and g.converged:
        same(r,s)
    if r.bootstrap is not None:
        np.testing.assert_equal(r.bootstrap.draws,s.bootstrap.draws)
        print("bootstrap",r.bootstrap.n_requested,r.bootstrap.n_failed)
    if label=="plain":
        for obj in [r,s,loads(dumps(r))]:
            c=obj.contrast(lambda p:p[1]-p[0],["msm[c]","msm[f]"])
            print("contrast",c.psi,c.ci)
            assert c.psi<0
        assert t.score_check(r).passed==t.score_check(s).passed
        assert str(r.diagnostics.score_equations())==str(s.diagnostics.score_equations())
        def points(obj):
            return [line.get_xdata() for ax in forest(obj).axes for line in ax.lines]
        np.testing.assert_equal(points(r),points(s))
    follow(r)

def oracle():
    capture=[]
    original=it._solve_fluctuation_bounded
    def record(y,q,h,w,mask,**kw):
        capture.append((y,h.observed,w,mask,kw["stop"]))
        return original(y,q,h,w,mask,**kw)
    root,solved,_=fit(937409101,"relative","last")
    assert root.converged
    def values(r):
        return np.array([e.psi for e in r.estimates.values()])
    print("solved",values(solved))
    for idx,cols,ks in [(None,{},[1,2]),(2,{},[3,4]),(2,{"id":"C"},[3,4]),(2,{"weights":"W"},[12]),(65,{},[3,4])]:
        for k in ks:
            opts={} if idx is None else settings(idx,"external")
            with patch.object(it,"_solve_fluctuation_bounded",record):
                f,r,_=fit(937409101 if idx is None else 837409100+idx,iterate="last",**(opts|dict(max_iter=k,cols=cols)))
            y,h,w,mask,stop=capture[-1]
            z=h*(w*np.where(True if mask is None else mask,y-f.targeted.observed,0))[:,None]
            if stop.units is not None:
                units,codes=np.unique(stop.units,return_inverse=True)
                sums=np.zeros((len(units),z.shape[1]))
                np.add.at(sums,codes,z)
                z=sums*len(units)/len(y)
            m=z.mean(axis=0)
            ratio=np.sqrt(len(z)*(m@np.linalg.solve(np.cov(z.T),m)))*np.log(len(z))
            np.testing.assert_allclose(ratio,f.rule_ratio)
            print("oracle",idx,cols,k,ratio)
            if idx is None:
                print("beta",values(r),"SE distance",abs(values(r)-values(solved))/[e.std_error for e in solved.estimates.values()])
run("oracle",oracle)
for label,opts in dict(plain={},weights=dict(cols={"weights":"W"}),pairs=dict(cols={"id":"C"}),reverse=dict(reverse=True),
    limits=dict(alpha=.9),repeats=dict(repeats=2),fold=dict(targeting_scheme="fold"),single=dict(risk=0.),
    refused=dict(n_bootstrap=3),bootstrap=dict(rule="relative",max_iter=500,n_bootstrap=3),
    target_weights=dict(target_weights=True),sample_size=dict(rule="sample_size")).items():
    run(label,lambda:attack(label,**opts))

def variation(scale,route):
    data,cols,extra=t.varied(route)
    model=t.axis(scale)
    if route=="dose":
        data,cols,model,extra=t.dosed(),t.CONTINUOUS,t.dose_axis(),{}
    if route=="reduction":
        data,cols,extra=t.frame(),{},dict(estimator=t.DRTMLE)
    if route=="fold":
        data,cols,extra=t.frame("feature"),{},dict(targeting_scheme="fold")
    r=t.fit(data,columns=cols,step_bound=.05,iterate="best",stopping="scaled_var",**model,**extra)
    follow(r)
for scale in ["identity","difference","log_ratio"]:
    for route in ["strata","clusters","weights","missing","fold"]+{"identity":["arms","dose"],"difference":["reduction"],"log_ratio":[]}[scale]:
        run(scale+" "+route,lambda:variation(scale,route))

from cleverly.validation.refute import refute
def refutation():
    for mode in ("best","last"):
        _,r,_=fit(837409102,"scaled_var",mode,**settings(2,"external"))
        report=refute(r,estimand="msm[c]",tests=("subset",),n_replicates=3,random_state=71)
        print(mode,str(report)[:160])
run("refutation",refutation)
def additional(scale,case):
    data=t.frame()
    extra={}
    cols={}
    if scale=="dose":
        data,cols,model=t.dosed(),t.CONTINUOUS,t.dose_axis()
    else:
        model=t.axis(scale)
    if case=="collaborative":
        extra.update(estimator=t.CTMLE,strategy="oat",oat_design="per_arm",treatment_learner=t.LogisticRegression(C=np.inf,max_iter=10000))
    elif case=="repeats":
        extra.update(repeats=2)
    elif case=="bootstrap":
        extra.update(n_bootstrap=3)
    elif case=="strata":
        data=data.assign(S=np.arange(len(data))%2)
        cols=cols|dict(strata=["S"])
    elif case=="clusters":
        data=data.assign(C=np.arange(len(data))//2)
        cols=cols|dict(id="C")
    elif case=="weights":
        data=data.assign(Wt=(np.arange(len(data))%11!=0).astype(float))
        cols=cols|dict(weights="Wt")
    elif case=="missing":
        seen=np.arange(len(data))%11!=0
        data=data.assign(Y=data.Y.where(seen),Seen=seen.astype(float))
        cols=cols|dict(delta="Seen")
        extra.update(missingness_learner=t.DummyClassifier())
    r=t.fit(data,columns=cols,step_bound=.05,iterate="best",**model,**extra)
    follow(r)
for scale in ["identity","difference","log_ratio","dose"]:
    for case in ["repeats","bootstrap"]+{"identity":[],"difference":["collaborative"],"log_ratio":[],"dose":["weights","clusters","strata","missing"]}[scale]:
        run(scale+" "+case,lambda:additional(scale,case))
