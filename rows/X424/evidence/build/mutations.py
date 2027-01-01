import inspect,importlib,warnings
from unittest.mock import patch
from cleverly.inference import _hidden as h
from tests.unit import test_policy_ratio_interval as t
tm=importlib.import_module("cleverly.estimators.tmle")
warnings.simplefilter("ignore")
def check(label,fn,a,b,test,*args):
    mod=inspect.getmodule(fn)
    src=inspect.getsource(fn)
    assert src.count(a)==1,a
    test(*args)
    space={}
    exec("from __future__ import annotations\n"+src.replace(a,b),vars(mod),space)
    with patch.object(mod,fn.__name__,space[fn.__name__]):
        try: test(*args)
        except AssertionError: print(label,test.__name__,args,"failed as required",flush=True)
        else: print(label,"SURVIVED",flush=True)
    assert getattr(mod,fn.__name__) is fn
for name,sub in [('initial F','J, K, arm.predictions[0][:,a], D'),('initial D','J, K, F, arm.predictions[0][:,a]'),('G for K','J, natural.chances[0][:,a], F, D'),('wrong reference','1-J, K, F, D')]:
    check(name,h._ratio_inputs,'return J, K, F, D','return '+sub,t.test_fraction_weighted_credit,.05)
check('fitted complete',tm._with_arm_components,'context.scaled if np.all','context.targeted.observed if np.all',t.test_fraction_complete_surface)
check('reversed',h._risk_moves,'q if v == 0','q if v == 1',t.test_fraction_moves,2.)
check('empty end',h._risk_moves,'(0.0, 1.0) if','(1.0,) if',t.test_fraction_moves,0.)
check('normalization',h.observed_variance,'p.weights / sums[group]','p.weights / len(group)',t.test_fraction_fold_units)
check('split ties',h._qualifying_cuts,'1e-9 *','0 *',t.test_fraction_moves,0.)
check('double credit',h.observed_variance,'** 2 - credit)\n            linear','** 2 - 2*credit)\n            linear',t.test_fraction_weighted_credit,.05)
check('square first',h.observed_variance,'left * arm.residuals[0] + right * natural.residuals[0]','np.hypot(left*arm.residuals[0],right*natural.residuals[0])',t.test_fraction_weighted_credit,.05)
check('fold absolute',h._ratio_reach,'fsum(change)','fsum(abs(change))',t.test_fraction_opposing_folds)
