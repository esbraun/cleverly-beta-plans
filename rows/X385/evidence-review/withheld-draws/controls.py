# controls of the classifier: each wrong kind must stay a stop
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import types, numpy as np, withheld
from cleverly.inference.influence import ParameterEstimate as P
def mk(status,psi=.5):
    e=P(name='m',psi=psi,influence_curve=np.linspace(-1,1,50),variance=.02,n=50,n_clusters=50)
    object.__setattr__(e,'inference',status); return e
mod=types.ModuleType('tests.studies._fake')
exec("def guard(estimate): raise RuntimeError('a non-finite estimate or standard error (rule L4): x')\ndef other(estimate): raise RuntimeError('something else')",mod.__dict__)
mod2=types.ModuleType('cleverly.fake'); exec("def guard(estimate): raise RuntimeError('a non-finite estimate or standard error (rule L4): x')",mod2.__dict__)
def r(f):
    try: f()
    except Exception as e: return withheld.refused(e)
    return 'no error'
c='constant_node_plugin'
print('read of std_error, withheld by the rule ->',r(lambda: mk(c).std_error))
print('read of ci ->',r(lambda: mk(c).ci)); print('read of pvalue ->',r(lambda: mk(c).pvalue))
print('guard, withheld ->',r(lambda: mod.guard(mk(c))))
print('guard, interval shown ->',r(lambda: mod.guard(mk('influence_curve'))))
print('guard, estimate not finite ->',r(lambda: mod.guard(mk(c,float('nan')))))
print('read of std_error, other status ->',r(lambda: mk('estimated_mechanism_plugin').std_error))
print('other message ->',r(lambda: mod.other(mk(c)))); print('guard raised in the library ->',r(lambda: mod2.guard(mk(c))))
