"""Run once with each tree and the review probes on PYTHONPATH."""
import warnings,hashlib
import numpy as np
import screen as s
from cleverly.estimators import AdaptiveIPTW,CTMLE,DRTMLE,TMLE
from cleverly.sensitivity.missingness import missingness_tilt
from sklearn.linear_model import LinearRegression
from cleverly.exceptions import CapabilityError
from tests.unit.test_policy_ratio_interval import _ratio
def emit(name,e,eligible=False):
    fields=[float(e.psi).hex(),hashlib.sha256(e.influence_curve.tobytes()).hexdigest(),e.support.label,str(e.inference),e.interval_scale,e.variance_source]
    if not eligible:
        fields.append(np.asarray([e.std_error,e.pvalue,*e.ci] if e.supplies_inference else [e.plugin_std_error,*e.plugin_interval],float).tobytes().hex())
    print(name,*fields)
def check(cls,route,missing,**kw):
    d,_=s.sample('few' if cls is TMLE else 'ordinary',5 if cls is TMLE else 9)
    if not missing:d=d.dropna().reset_index(drop=True)
    k=np.arange(len(d))
    args={}
    if route in ('weights','strata','cluster'):
        d['Z']={'weights':(k%13!=0)*37.,'strata':k%2,'cluster':k//4}[route]
        args[{'cluster':'id'}.get(route,route)]='Z'
    if route in ('zero','one'):d.Y=d.Y*0+int(route=='one')
    names=('ate','par','paf','ey0','ey_obs','rr','or') if cls is TMLE and route!="fold" else ('ate','par','paf')
    print(cls.__name__,route,missing)
    with warnings.catch_warnings(record=True) as notes:
        warnings.simplefilter('always')
        try:
            f=cls(outcome_learner=s.c.ix(),treatment_learner=s.c.lr(),missingness_learner=s.c.ix(),simultaneous=False,cross_fit=route in ('stack','repeat','fold'),n_folds=5,repeats=3 if route=='repeat' else 1,cv_evaluation=route=='fold',random_state=5,estimands=names,**kw).fit(d,delta='R' if missing else None,treatment='A',outcome='Y',covariates=['W','Z'] if route=='strata' else ['W'],**args).single()
        except (CapabilityError,ValueError) as err:
            print(type(err).__name__,str(err))
            return
        for key,e in f.estimates.items():
            emit(key,e,key.startswith('paf') and route!='cluster')
        if route=='plain' and missing and cls is TMLE:
            for kind in ('rr','or'):emit('derived'+kind,f.ratio('ey0','ey_obs',kind=kind))
            frame=missingness_tilt(f,[-1.,1.]).to_frame()
            print(frame.to_csv(index=False,float_format=lambda x:float(x).hex()))
        print([(w.category.__name__,str(w.message)) for w in notes])
emit('generic',_ratio())
for missing in [False,True]:
    for route in ['plain','cluster','weights','strata','stack','repeat','fold','zero','one']:
        check(TMLE,route,missing)
    for form in ['one_step','targeted']:check(AdaptiveIPTW,form,missing,form=form)
    check(CTMLE,'selector',missing)
    check(CTMLE,'oat',missing,strategy='oat',oat_design='per_arm')
    check(DRTMLE,'dr',missing,reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression())
