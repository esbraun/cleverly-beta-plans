"""Compare numeric bytes and decisions, including warnings emitted during fits and reads."""
import hashlib
import warnings
import numpy as np
import pandas as pd
from cleverly.msm import MSM
from cleverly.inference import make_estimate
from cleverly.inference.results import linear_functional
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import LTMLE
from tests.unit.test_longitudinal_parameter_names import COLS, OPTS
from tests.unit import test_dose_response as dose, test_continuous_survival_functionals as exact
from tests.unit.test_small_sample_scale import _logistic_fit
from tests.unit.test_restricted_mean_estimand import _engine, _container

def record(tag, e):
    nums = [e.psi,e.variance,e._plugin_std_error(),*e.plugin_interval,e._added,e._hidden,
            e._plugin_wald_test(None).pvalue]
    digest = hashlib.sha256(np.asarray(nums,dtype='<f8').tobytes()+e.influence_curve.tobytes())
    digest.update(str(e.support).encode())
    print(tag,e.name,e.interval_scale,e.inference,e.support.label,digest.hexdigest(),flush=True)

def all_rows(tag,fit):
    for k,e in sorted(fit.estimates.items()):
        record(tag,e)

with warnings.catch_warnings(record=True) as seen:
    warnings.simplefilter('always')
    frame=make_longitudinal_survival(n=140, seed=40491988)[0]
    a=LTMLE({'never':0,'always':1},restricted_horizons=(2,),**dict(OPTS,n_folds=5,random_state=40491987)).fit(frame,**COLS)
    all_rows('unit',a)
    names=[f'risk_regimen[{p} @ t=1]' for p in ('always','never')]
    for d in (1,100):
        e=a.contrast(lambda p:d*(p[0]-p[1]),names)
        print('callback',d,e.plugin_interval)
        record('callback',e)
    record('log ratio',a.contrast(lambda p:np.log(p[0]/p[1]),names))
    for w,c in [([7,-6.999999999999999],0),([7,-7],1),([0,0],0),([0],0)]:
        record('general',linear_functional(a.estimates,dict(zip(names,w)),constant=c,n=140,name='x',scale='difference'))
    all_rows('uneven',_engine(restricted_horizons=(5.,)).fit(_container((1.,2.,5.,7.))))
    all_rows('exact',exact._fit())
    all_rows('dose',dose._fit(dose._sample(1200,3),dose.FIT_CURVE))
    rng=np.random.default_rng(40491988)
    df=pd.DataFrame(dict(W=rng.normal(size=300),Y=rng.binomial(1,.45,300),A=rng.binomial(1,.5,300)))
    all_rows('msm',_logistic_fit(df,msm=MSM.linear(modifiers=('W',),interaction=False)))
    costs={k:make_estimate(k,p,rng.normal(size=300),n=300,scale='level',rule_widened=False,outcome_family='gaussian') for k,p in [('a',15.),('b',9.)]}
    record('cost',linear_functional(costs,{'a':1.,'b':-1.},n=300,name='cost',scale='difference'))
    for w in seen:
        print(w.category.__name__, str(w.message))
