"""Replace only the live function body and always restore it."""
import inspect
import importlib
from tests.unit import test_positive_observations as t

def check(module, name, old, new, witness):
    f=getattr(importlib.import_module('cleverly.'+module),name)
    original=f.__code__
    s=inspect.getsource(f)
    assert old in s,old
    scope={}
    exec('from __future__ import annotations\n'+s.replace(old,new), f.__globals__,scope)
    witness()
    try:
        f.__code__=scope[name].__code__
        try:
            witness()
        except (AssertionError, ValueError, t.pytest.fail.Exception) as e:
            print(name,old,'->',new,'caught',type(e).__name__,flush=True)
        else:
            raise AssertionError('survived '+name)
    finally:
        f.__code__=original
    witness()

for kind in ('variance','covariance'):
    check('inference.cluster','influence_'+kind,'positive_count < n','False',t.test_centering)
check('inference.influence','make_estimate','influence_curve=ic,','influence_curve=ic + 1e-16,',t.test_zero_curve)
check('longitudinal.estimator','_estimates','centring=excluded_mass if not supplies_inference(status) else None','centring=None',t.test_cluster)
seq='longitudinal.sequential'
check(seq,'_mixed_node_density','if active and all','if False and all',t.test_identity)
check(seq,'_mixed_node_density','if active and all','if active or all',t.test_moving)
check(seq,'known_product_refusal','positive_rows(data.weights, masks.following(time))','masks.following(time)',t.test_declared)
check(seq,'_node_records','positive_rows(data.weights, rows_at(time))','rows_at(time)',lambda:t.test_counts(t.LTMLE))
check('validation.longitudinal','_longitudinal_stagewise','node.trained_on & positive','node.trained_on',lambda:t.test_counts(t.LTMLE))
check('validation.longitudinal','_sdr_node_row','step.trained_on & positive','step.trained_on',lambda:t.test_counts(t.SDR))
check('validation._sampled_refute','check_sample','_check_tuples(result, retained, rows)','pass',t.test_required)
check('validation._sampled_refute','check_sample','rows[positive[rows]]','rows',t.test_owned_cells)
check('interventions.policy','check_excluded_cells','if not columns','if True or not columns',t.test_missing_before_sample)
print('all restored')
