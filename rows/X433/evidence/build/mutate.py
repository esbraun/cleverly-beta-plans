"""Execute one changed function in a fresh namespace and restore after each check."""
import inspect,importlib
from unittest.mock import patch
from cleverly.inference import _hidden as h
tmle=importlib.import_module("cleverly.estimators.tmle")
from cleverly.sensitivity import _tilt_targeting as tilt
from tests.unit import test_independent_attributable as test,test_tilted_attributable as tilted

def witness():
    test.test_empty_witness(3,9,'par',1,.00766348)
def shifted():
    test.test_empty_witness(2,55,'par',1,.004690)
def enum():
    tilted._whole_prefixes(True)
def noisy():
    test.test_noisy_inputs()
def signed():
    test.test_signed_empty()
def run(label,f,old,new,check):
    module=inspect.getmodule(f)
    src=inspect.getsource(f)
    assert old in src,old
    ns=vars(module).copy()
    exec("from __future__ import annotations\n"+src.replace(old,new),ns)
    with patch.object(module,f.__name__,ns[f.__name__]):
        try:
            check()
        except AssertionError:
            print(label,check.__name__,'RED',flush=True)
        else:
            raise AssertionError(label+' survived')
    assert getattr(module,f.__name__) is f

for k,repl in enumerate(('1-J','natural.chances[0][:,a]','arm.predictions[0][:,a]','arm.predictions[0][:,a]')):
    parts=['J','K','F','D']
    original=', '.join(parts)
    parts[k]=repl
    run('JKFD'[k],h._ratio_inputs,'return '+original,'return '+', '.join(parts),noisy)
for label,old,new,check in [
 ('swap','*curves, len(B)','*curves[::-1], len(B)',noisy),
 ('sign','n - i','n + i',signed),
 ('fold','(n - i) / len(B)','(n - i)',signed),
 ('mask','take = np.repeat(empty,','take = np.repeat(~empty,',enum),
 ('zero','use = base > 0','use = base >= 0',test.test_zero_mass_follower),
 ('agree','and natural.tilt is None:',':',enum),
 ('omit','noise_ids, curves = np.arange(len(group)), iid','noise_ids, curves = np.arange(len(group)), tuple(x*0 for x in iid)',witness)]:
    run(label,h.observed_variance,old,new,check)
run('covariance',h._cluster_noise,'gram = amounts @ amounts.T','gram = np.diag(np.diag(amounts @ amounts.T))',noisy)
run('PAF sign',h._cluster_noise,'-1 / o','1 / o',noisy)
run('pole',h._moved_means,'o > guard','o >= guard',test.test_spacing)
run('response',h._ratio_inputs,'*response_pair','*response_pair[::-1]',enum)
run('local n',tmle._with_arm_components,'obs.influence_curve / len(rows)','obs.influence_curve',witness)
run('tilt n',tilt.targeted_tilt_estimates,'own / size','own',shifted)
for check in (noisy,signed,test.test_spacing,test.test_zero_mass_follower,witness,shifted,enum):
    check()
print('restored GREEN')
def atoms():
    test.test_weighted_atoms(.012,-1.)
for expr in ('y - outcome','outcome - h','delta - mechanism'):
    run(expr,tilt.residual_block,expr,' - '.join(reversed(expr.split(' - '))),atoms)
run('natural sign',h._cluster_noise,'b / o**2','-b / o**2',noisy)
run('PAF fold',h._cluster_noise,'z / k','z',test.test_trailing_mask)
atoms()
test.test_trailing_mask()
print('restored signs GREEN')
