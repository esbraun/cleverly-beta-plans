from reports import *
from cleverly.longitudinal.estimator import _refit_bound
from cleverly import plotting
from matplotlib import pyplot as plt
from tests.unit import test_learned_rule_arms as rule

def attempt(kind,case):
    frame=t._frame()
    settings=dict(n_folds=5,repeats=2)
    extra={}
    if case=="cluster":frame["group"]=np.arange(len(frame))%12;extra["id"]="group"
    if case=="strata":extra.update(strata=["few"],covariates=["W","L2","few"])
    if case=="weight":
        frame["wt"]=(np.arange(len(frame))%4!=0)*1.
        extra["weights"]="wt"
    if case=="missing":
        frame["seen"]=(np.arange(len(frame))%7!=0)*1.
        frame.loc[frame.seen==0,"Y"]=np.nan
        if kind is t.TMLE:extra["delta"]="seen"
        else:frame["first"]=1;extra["censoring"]=["first","seen"]
        settings["missingness_learner" if kind is t.TMLE else "censoring_learner"]=t.GLM()
    if case=="constant":frame["Y"]=0
    if case=="scaled":
        frame["Y"]=1000*(frame.Y+frame.W)
        settings["q_bounds"]=(-6000,6000)
    if case=="bootstrap":settings["n_bootstrap"]=4
    if case=="limit":settings.update(n_folds=2,repeats=1)
    if case=="nonconvergence":settings.update(max_iter=1,tol=1e-14)
    if case=="supplied":
        settings["split_plan"]=t.SplitPlan.from_folds([t.random_partition(240,5,seed=s) for s in (501,502)])
    if kind is t.BlipProjection:
        settings.pop("repeats")
        settings["n_folds"]=2
        r=kind(outcome_learner=t.GLM(),treatment_learner=t.GLM(),random_state=0,**settings).fit(frame,**t._columns(t.LTMLE,**extra))
        node=loads(dumps(r)).node_fit(1)
        return digest([r.estimates,node.data.baseline,{k:v.psi for k,v in node.estimates.items()}])
    engine=t._estimator(kind,**settings)
    r=engine.fit(frame,**t._columns(kind,**extra))
    if hasattr(r,"single"):r=r.single()
    g=loads(dumps(r))
    assert digest(r.estimates)==digest(g.estimates)
    output=[g.estimates,dict(g.repeat_spread()),getattr(g,"bootstrap",None)]
    if kind is t.TMLE:
        fig=plotting.repeats(g,name=next(iter(g.estimates)))
        axis=fig.axes[0]
        output.append([a.get_xdata() for a in axis.lines])
        output.append([a.get_extents().bounds for a in axis.patches])
        plt.close(fig)
    else:
        output.append(longitudinal_truncation_curve(g,[.01,.05]))
    return digest(output)

for kind in (*t.ESTIMATORS,t.BlipProjection):
    for case in ["weight","cluster","missing","strata","bootstrap","supplied","constant","scaled","limit","nonconvergence"]:
        if kind!=t.TMLE and case not in ("weight","cluster","bootstrap","missing","supplied"):continue
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            try:out=attempt(kind,case)
            except Exception as e:out=type(e).__name__+" "+str(e)[:80]
            print(kind.__name__,case,out,digest([(w.category.__name__,str(w.message)) for w in seen]))
warnings.simplefilter("ignore")
r=t._fit(t.LTMLE,n_folds=5)
print("fitted",digest(_refit_bound(r,r.repeats[0],r.config.g_bounds).estimates))
