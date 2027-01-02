"""Temporarily substitute one function body, then restore even on failure."""
import inspect
import warnings
from tests.unit import test_msm_event_visits as t
from cleverly.longitudinal import estimator as e, sequential as s
from cleverly.inference import _projection_leverage as p, influence as i, results as r

def check(label,fn,key,replacement,test,*args):
    source=inspect.getsource(fn)
    assert key in source
    ns={}
    exec('from __future__ import annotations\n'+source.replace(key,replacement,1),fn.__globals__,ns)
    saved=fn.__code__
    try:
        fn.__code__=ns[fn.__name__].__code__
        test(*args)
    except AssertionError as error:
        trace=error.__traceback__
        while trace.tb_next:
            trace=trace.tb_next
        print(label,test.__name__,trace.tb_lineno,'failed')
    else:
        raise RuntimeError(label+' survived')
    finally:
        fn.__code__=saved
    test(*args)
    print('restored pass')

warnings.simplefilter('ignore')
c=e._msm_event_hits
m=e._msm_estimates
read='failed[column] or loaded[:, cell, column].any()'
loop='for t, value in sorted(_constant_endpoints(f))'
check('skip',c,'if engine not','if True or engine not',t.test_two_empty_plans)
check('global',m,read,'True',t.test_selective,t.SDR,'identity')
check('calendar',c,loop,'for t,value in [(step.time,0.) for step in f.steps if not data.event_by(step.time)[step.trained_on].any()]',t.test_calendar,t.SDR)
check('last only',c,loop,loop+' if t == f.horizon',t.test_cause_and_time)
check('pool causes',c,'model.cause','None',t.test_cause_and_time)
check('zeros only',c,loop,loop+' if value == 0',t.test_cause_and_time)
check('ignore weights',s._constant_endpoints,'step.trained_on & live','step.trained_on',t.test_positive_weight)
check('rows for clusters',p._linear_correct,'DecidingDesign(by_unit, by_row','DecidingDesign(by_row, by_row',t.test_cluster_units)
check('raw column',m,read,'x[:,cell,column].any()',t.test_selective,t.SDR,'identity')
with t.pytest.MonkeyPatch.context() as patch:
    check('discard small loadings',m,read,'('+read+') and abs(np.linalg.inv(x[0])[column,cell])>.01',t.test_recoding,patch)
check('first split',i.median_estimates,'_event_union(parts)','_event_union(parts[:1])',t.test_split_union)
check('omit contrast',r.smooth_contrast,'_event_union(inputs)','()',t.test_selective,t.SDR,'identity')
check('forget replay',e._refit_bound,'engine=recipe.estimator,','engine="tmle",',t.test_readers)
