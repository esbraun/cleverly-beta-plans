"""Replace one live function, check the witness, undo and rerun it."""
import inspect,textwrap,warnings,traceback
import pytest
from cleverly.inference import _hidden as h
from cleverly.inference.influence import ParameterEstimate as pe
from cleverly.longitudinal import sequential as s
from tests.unit import test_level_loading as b,test_level_mean as t
warnings.simplefilter('ignore')
def cap():
    with pytest.MonkeyPatch.context() as mp:
        b.test_fallback(mp,1,False)
for label,obj,fn,old,new,test,args in [
    ('quadrature',pe,'_resolve_mean','2 * math.sqrt(self.variance) + extra','extra',t.test_seven,('raw',)),
    ('full mass',h,'_level_shift','-np.expm1(-budget / x.size)','1.',t.test_counts,(10000,1,.2)),
    ('no mass',h,'_mean_shift','_level_shift(x, mass, alpha)[1]','_level_shift(x, mass, alpha)[0]',t.test_retention,()),
    ('ignore retention',h,'_mean_shift','w[live] * carried[live]','w[live] * np.where(carried[live]>0,2.,0.)',t.test_retention,()),
    ('delete coefficient',h,'_mean_shift','np.abs(score[rows])','np.abs(score[rows])[1:]',t.test_counts,(1000,5,.4)),
    ('double weight',h,'_mean_shift','np.abs(score[rows])','np.abs(score[rows])*w[rows]',t.test_seven,('heavy',)),
    ('uncapped',s,'boundary_loadings','capped = min(bound, 0.5)','capped = bound',cap,())]:
    f=getattr(obj,fn)
    src=textwrap.dedent(inspect.getsource(f))
    assert old in src,old
    scope={}
    exec("from __future__ import annotations\n"+src.replace(old,new,1),f.__globals__,scope)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(obj,fn,scope[fn])
        try: test(*args)
        except AssertionError as e: print(label,test.__name__,traceback.extract_tb(e.__traceback__)[1].line, 'FAILED',flush=True)
        else: raise RuntimeError(label)
    test(*args)
    print('restored PASS',flush=True)
