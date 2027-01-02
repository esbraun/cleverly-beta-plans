"""Independent units for fits, serialized reports, refits, bootstrap and bound replays."""
import sys, warnings
from dataclasses import replace
import numpy as np
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import LTMLE, LongitudinalData
from cleverly.estimators.serialize import dumps,loads
from cleverly.longitudinal.estimator import _refit_bound,_fitted_replay_matches
from tests.unit.test_longitudinal_parameter_names import COLS,OPTS
from tests.unit.test_replicate_weights_longitudinal import _survival_frame,SURVIVAL
warnings.simplefilter('ignore')
plans={'never':0,'always':1}
opts=dict(OPTS,n_folds=5,random_state=40491987)
f=make_longitudinal_survival(n=140,seed=40491988)[0]
data=LTMLE(plans,**opts).fit(f,**COLS).data
print("missing outcomes",int(f[list(COLS['outcome'])].isna().sum().sum()))
def strata():
    frame,design=_survival_frame(20,20,40491988,'BRR')
    frame['stratum']=(np.arange(len(frame))%20)//2
    return LongitudinalData.from_time_to_event(frame,weights='wt',replicates=replace(design,strata='stratum'),**SURVIVAL)

def check(a,b):
    from tests.unit.test_restricted_mean_estimand import _same_units
    _same_units(a,b,7.)
    if a.bootstrap is not None:
        x,y=a.bootstrap,b.bootstrap
        assert x.support.label==y.support.label and x.n_failed==y.n_failed
        assert x.n_replicates>1
        np.testing.assert_allclose(np.r_[x.std_error,x.ci,x.draws],np.r_[y.std_error,y.ci,y.draws]/7,rtol=2e-11,atol=2e-13)
def run(tag,container,**kw):
    def build(d,refit=False):
        settings=opts|kw
        if tag.startswith("retarget"): settings.pop("pseudo_learner")
        engine=LTMLE(plans,restricted_horizons=(2*d,), **settings)
        return (engine.refit if refit else engine.fit)(replace(container,time_grid=tuple(float(i*d) for i in range(1,container.n_times+1))))
    def compare(a,b):
        for k in a.restricted_index:
            if ' vs ' in k:
                check(a.estimates[k],b.estimates[k])
                if a.bootstrap is not None:
                    np.testing.assert_allclose(a.bootstrap.draws[k],b.bootstrap.draws[k]/7,rtol=2e-11,atol=2e-13)
        for method in ('rmst','rmtl'):
            check(getattr(a,method)('never',2,versus='always'),getattr(b,method)('never',14,versus='always'))
    a,b=build(1),build(7)
    compare(a,b)
    print(tag,'first',a.rmst('always',2,versus='never').interval_scale,flush=True)
    compare(a,loads(dumps(b)))
    if not kw.get('n_bootstrap'):
        compare(build(1,True),build(7,True))
    print(tag,'saved and refits',flush=True)
    for x,y in zip(a.repeats,b.repeats,strict=True):
        for bounds in (a.config.g_bounds,(.3,.7)):
            l,r=_refit_bound(a,x,bounds),_refit_bound(b,y,bounds)
            if bounds==a.config.g_bounds:
                assert _fitted_replay_matches(a,x,l) and _fitted_replay_matches(b,y,r)
            for k in a.restricted_index:
                if ' vs ' in k:
                    check(l.estimates[k],r.estimates[k])
    print(tag,'OK',flush=True)

cases={'censored':(data,{}),'weighted':(replace(data,weights=np.where(np.arange(140)%5,1.25,0.)),{}),
       'cluster':(replace(data,cluster=np.arange(140)%20),{}),'onefold':(data,dict(n_folds=1)),
       'repeats':(data,dict(repeats=3)),'hazard':(data,dict(survival_model='hazard',targeting='one_step')),
       'strata':(strata(),dict(repeats=3))}
cases['retarget']=(LongitudinalData.from_frame(f,**(COLS|dict(time_varying=((),())))),dict(survival_model='hazard',targeting='one_step'))
cases['design']=(strata(),dict(n_folds=1))
cases['bca']=(data,dict(n_folds=1,bootstrap_interval='bca'))
for tag,(container,kw) in cases.items():
    for boot in (False,True):
        name=tag+('-bootstrap' if boot else '')
        if len(sys.argv)>1 and name not in sys.argv[1:]: continue
        try:
            run(name,container,**(kw|({'n_bootstrap':4} if boot else {})))
        except Exception as exc:
            import traceback
            print(name,type(exc).__name__,str(exc)[:240],traceback.extract_tb(exc.__traceback__)[-1].lineno,flush=True)
