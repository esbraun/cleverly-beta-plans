import warnings,sys
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"probes"))
from base import fit,data
from amend import draw,bounds
from cleverly.estimators.serialize import dumps,loads
from cleverly.sensitivity.missingness import _tilt_targets
from cleverly.sensitivity._tilt_targeting import targeted_tilt_estimates
from cleverly.exceptions import CapabilityError
warnings.simplefilter("ignore")
keys=("ey0","ey_obs","par","paf")
for mode in sys.argv[1:] or ("ids","mixed","shared","unequal","shrink","ref","extrap","zero","strata","fold","repeat","jk","bootstrap","weighted","singleton"):
    design=mode if mode in ("mixed","shared","unequal","shrink","jk") else "ids"
    d,_=data("ref_p2" if mode=="ref" else "few",25 if mode=="ref" else 2,design)
    opts={}
    kw={"id":"Z"}
    if mode in ("extrap","zero","repeat","bootstrap","strata","weighted"):
        d,_,_=draw("extrap",3)
    if mode=="singleton": d.Z=np.arange(len(d))
    if mode=="strata":
        d["X"]=d.Z%2; design="smooth"
        kw["strata"]="X"
    if mode in ("weighted","zero"):
        d["wt"]=np.where(np.arange(len(d))%13,1.+d.W,0.)
        kw["weights"]="wt"
    if mode=="bootstrap": opts["n_bootstrap"]=3
    if mode in ("extrap","repeat","fold","zero"):
        opts.update(cross_fit=True,n_folds=5)
    if mode=="repeat": opts["repeats"]=3
    if mode=="fold":
        d=d.dropna().reset_index(drop=True); d=d.iloc[:len(d)//4*4].copy(); d.Z=np.arange(len(d))//4
        opts["cv_evaluation"]=True
    f=fit(d,keys,design,opts,**kw)
    saved=loads(dumps(f))
    print(mode,flush=True)
    if mode not in ("repeat","fold","jk","strata"):
        replay,_=f.estimator.retarget(f.data,f.nuisance,estimands=keys)
    for key,x in f.estimates.items():
        if not key.startswith(("par","paf")): continue
        print(key,x.psi,x._added,x.inference,x.stamped_df,x.plugin_interval,flush=True)
        assert saved[key].plugin_interval==x.plugin_interval
        if mode=="repeat":
            parts=[r.estimates[key] for r in f.repeats]
            assert x._added==0
            np.testing.assert_allclose(x.variance-x._split_base+np.median([p.variance+(p.psi-x.psi)**2 for p in parts]),np.median([p.variance+p._added+(p.psi-x.psi)**2 for p in parts]))
            continue
        assert x._contrast.grouped==(mode!="singleton")
        if mode not in ("fold","jk","strata"):
            np.testing.assert_allclose(x._added,replay[key]._added,atol=1e-11)
        if mode=="bootstrap": assert x.bootstrap is not None
        if mode=="jk": assert x.replicate is not None
        if mode not in ("strata","fold","jk","singleton") and key=="paf":
            expected=bounds(f,d.Z.to_numpy(),(.155,.0925))[1]
            np.testing.assert_allclose(x._contrast.bound,expected,atol=1e-10,rtol=1e-9)
    if mode=="ids":
        tilt,_=targeted_tilt_estimates(f,f.repeats[0],list(_tilt_targets(f).values()),0.,dict.fromkeys(f.data.arm_codes,1.))
        for k in ("par","paf"):
            print("zero tilt",k,tilt[k]._added,f[k]._added)
            np.testing.assert_allclose(tilt[k]._added,f[k]._added,atol=1e-11)
print("routes passed")
