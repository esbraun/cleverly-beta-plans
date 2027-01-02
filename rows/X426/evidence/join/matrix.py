"""Run once per source root. Only unregistered unit fixtures."""
import hashlib, json, warnings
import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly.sensitivity.missingness import missingness_tilt
from tests.unit.test_policy_ratio_interval import _mar_data, _ix, _lr

keys=("ey0","ey1","ey_obs","ate","rr","par","paf")
def digest(x):
    return hashlib.sha256(repr(x).encode()).hexdigest()
def metrics(e):
    return [e.psi,e.variance,e._added,e.plugin_std_error,*e.plugin_interval,e.stamped_df,
            e.inference,e.support.label,e.support.reason,e.interval_scale,
            hashlib.sha256(e.influence_curve.tobytes()).hexdigest()]
def run(group,mode,option):
    frame=_mar_data()
    i=np.arange(len(frame))
    frame["Z"]=i//4
    frame["S"]=(i//4)%2
    frame["wt"]=np.where(i%13,1.+i%5,0.)
    args=dict(treatment="A",outcome="Y",delta="R",covariates=["W"])
    if group: args["id"]="Z"
    if option in ("weight","strata","boot"):args["weights"]="wt"
    if option=="strata":args.update(strata="S",covariates=["W","S"])
    model=TMLE(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),
        cross_fit=mode!="sample",n_folds=5,repeats=3 if mode=="repeat" else 1,
        simultaneous=False,random_state=71,estimands=keys,n_bootstrap=3 if option=="boot" else 0)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        f=model.fit(frame,**args).single()
        saved=loads(dumps(f))
        results={k:metrics(e) for k,e in f.estimates.items()}
        for k,e in f.estimates.items():
            assert repr(metrics(saved[k]))==repr(results[k])
            if option=="boot":assert e.bootstrap is not None
        for j,split in enumerate(f.repeats):
            replay,_=model.retarget(f.data,split.nuisance,estimands=f.config.estimands)
            for k,e in split.estimates.items():
                np.testing.assert_allclose([e.psi,e._added],[replay[k].psi,replay[k]._added],atol=1e-12,rtol=0)
        def sweep(fit):
            return missingness_tilt(fit,[-1.,0.,1.],estimands=keys).to_frame()
        t=sweep(f)
        pd.testing.assert_frame_equal(t,sweep(saved),check_exact=True)
        tilted={str(row.gamma)+"/"+row.estimand:[row.psi,row.std_err,row.ci_lower,row.ci_upper,row.interval_status] for row in t.itertuples()}
        notes=sorted(set((v.category.__name__,str(v.message)) for v in caught))
    print(json.dumps([group,mode,option,results,tilted,notes],default=str),flush=True)
for group in (True,False):
    for mode in ("sample","five","repeat"):
        for option in ("plain","weight","strata","boot"):
            if option=="boot" and mode!="sample":continue
            run(group,mode,option)
