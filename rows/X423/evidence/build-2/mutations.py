"""Change one expression at a time in memory and rerun after restoring it."""
import inspect,textwrap,warnings
import pytest
from cleverly.fluctuation import iterative as it,one_step as os
from cleverly.fluctuation._basis import FreeBasis
from cleverly.longitudinal import hazard as hz
from tests.unit import test_stopping_rule as p,test_hazard_targeting_rules as h
warnings.simplefilter('ignore')
def check(fn,before,after,test,**kw):
    src=textwrap.dedent(inspect.getsource(fn))
    assert src.count(before)==1
    ns=fn.__globals__.copy()
    exec('from __future__ import annotations\n'+src.replace(before,after),ns)
    saved=fn.__code__
    def run():
        with pytest.MonkeyPatch.context() as mp:
            test(monkeypatch=mp,rule='scaled_var',**kw)
    try:
        fn.__code__=ns[fn.__name__].__code__
        run()
    except AssertionError:
        print(fn.__qualname__,before,'detected',test.__name__,kw)
    else:
        raise AssertionError('survived '+before)
    finally:
        fn.__code__=saved
    run()
    print('restored, passed')
check(it._rule_state,'thresholds / factor','thresholds',p.test_zero_mass_when_each_fold_is_targeted,weighted=False)
joint=p.test_joint_walk_with_zero_weight_rows
check(FreeBasis.direction,'step / np.sqrt(score_factor)','step',joint,algorithm='one_step',cap=2)
for fn,alg in [(os._solve_one_step_free,'one_step'),(it._solve_fluctuation_bounded,'iterative')]:
    check(fn,'basis.direction(state, score_factor)','basis.direction(state)',joint,algorithm=alg,cap=100)
haz=h.test_hazard_walk_with_zero_weight_rows
check(hz._rule_state,'_unit_weights(inputs.weights, stop)','np.allclose(inputs.weights,1.)',haz,model=False,cap=100)
check(hz._TermRule.judge,'_unit_weights(weights, self._stop)','np.allclose(weights,1.)',haz,model=True,cap=100)
check(hz.walk_curve,'curves[..., stop.positive] * stop.share','curves',haz,model=False,cap=2)
check(hz.walk_curve,'curves[..., stop.positive] * stop.share','curves[..., stop.positive]',haz,model=True,cap=2)
check(hz._TermRule.__init__,'flat @ flat.T / count','flat @ flat.T / inputs.n',haz,model=True,cap=2)
