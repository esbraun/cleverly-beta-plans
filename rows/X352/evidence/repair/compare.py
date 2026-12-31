"""Run once per tree. Compare exact numeric representations and user-visible records."""
import warnings,json,hashlib
from pathlib import Path
import cleverly
import numpy as np
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
from tests.unit import test_contrast_conveniences as cc,test_case_control as case,test_replicate_weights as rw,test_continuous_survival_functionals as cs
from tests.unit.test_correlated_contrast_interval import _pair
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
import pandas as pd
out={}
def save(key,e):
    out[key]=dict(values=[float(x).hex() for x in (e.psi,e.variance,e.std_error,*e.ci,e.pvalue,e.wald_test().statistic,e._added)],curve=hashlib.sha256(np.asarray(e.influence_curve).tobytes()).hexdigest(),label=e.support.label,reason=e.support.reason,scale=e.interval_scale,status=e.inference,summary=str(e.summary()),table=str(e.to_dict()))
def pair(key,fit,a="ey1",b="ey0"):
    for kind in ("rr","or"):
        for x,y in [(a,b),(b,a)]:save(key+kind+x,fit.ratio(x,y,kind=kind))
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    f=cc.binary_fit.__wrapped__()
    for k in ('rr','or'):save('target '+k,f[k])
    pair('static',f)
    frame,_=cc.make_clustered(n=600,seed=5,cluster_size=10)
    f=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,random_state=5,estimands=("ey1","ey0"),simultaneous=False).fit(frame,outcome="Y",treatment="A",covariates=["W1","W2"],id="cluster").single()
    save("cluster",f.ratio("ey1","ey0"))
    frame,design=rw._brr_frame()
    f=rw._fit(rw._tmle(),rw._data(frame,replicates=design))
    pair('replicate',f)
    for se in (0.,.01):
        f=case._fit(se)
        for k in ("rr","or"):
            if k in f.estimates:save('case '+str(se)+k,f[k])
    f=cs._fit()
    pair("continuous",f,"cif_regimen[treated, death @ t=1]","cif_regimen[control, death @ t=1]")
    rng=np.random.default_rng(44)
    n=2000
    frame=pd.DataFrame({k:rng.binomial(1,.4,n) for k in ("W","A","B","Y")})
    f=LTMLE({"always":(1,1),"never":(0,0)},reference="never",n_folds=1,random_state=0,simultaneous=False,outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(frame,outcome="Y",treatment=("A","B"),baseline=("W",),time_varying=((),()))
    pair("regimens",f,"ey_regimen[always]","ey_regimen[never]")
    save("difference",_pair())
    from tests.unit.test_missingness_tilt_targeted import _fit, _tilt_targets
    from cleverly.sensitivity.missingness import _targeted_tilt
    f=_fit()
    for gamma in (-1.,0.,1.):
        estimates=_targeted_tilt(f,list(_tilt_targets(f).values()),gamma,dict.fromkeys(f.data.arm_codes,1.))
        for kind in ('rr','or'):
            save('tilt '+str(gamma)+kind,estimates[kind])
    out["warnings"]=[(w.category.__name__,str(w.message)) for w in caught]
p=Path(__file__).with_name(Path.cwd().name+'.json')
p.write_text(json.dumps(out,sort_keys=True,indent=1)+'\n',encoding='utf-8',newline='\n')
print(len(out)-1,hashlib.sha256(p.read_bytes()).hexdigest())
