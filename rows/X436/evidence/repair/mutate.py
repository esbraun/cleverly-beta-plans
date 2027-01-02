"""In-memory mutations. No file is edited. Run from the library root."""
import inspect
import warnings
import pytest
from cleverly.interventions import policy
from cleverly.longitudinal import estimator
from cleverly.sensitivity import _tilt_targeting as tilt
from tests.unit import test_positive_observations as pos, test_required_cells as cells
warnings.simplefilter('ignore')
def mutate(module,name,old,new,case):
    original=getattr(module,name)
    source=inspect.getsource(original)
    assert old in source,old
    env=vars(module).copy()
    exec('from __future__ import annotations\n'+source.replace(old,new),env)
    try:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(module,name,env[name])
            case(mp)
    except (AssertionError,pytest.fail.Exception) as e:
        print(name,old,'detected',type(e).__name__,str(e)[:80])
    else: raise AssertionError('escaped '+name)
    assert getattr(module,name) is original
for panel in (True,False):
    mutate(policy,'check_required_cells','if not columns:', 'if not columns or np.all(weights>0):',lambda mp:cells.test_before_learning(mp,panel,'classifier',0))
mutate(policy,'check_required_cells','keep = rows & (weights > 0)','keep = rows',lambda mp:cells.test_before_learning(mp,True,'density',-1))
mutate(estimator,'_estimates','withheld_mass = data.weights if data.is_weighted else None','withheld_mass = data.weights if positive_count < data.n else None',lambda mp:pos.test_cluster(True))
mutate(tilt,'targeted_tilt_estimates','positive_count=positive_count,','',lambda mp:pos.test_zero_tilt_count())
print("all restored")
