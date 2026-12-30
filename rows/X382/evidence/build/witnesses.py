"""Controls for the numerical and propagation assertions in section 4."""
from pathlib import Path
exec(Path(__file__).with_name('mutations.py').read_text().split("s='longitudinal.sequential'")[0])
s='longitudinal.sequential'
for old,new in [('values[0] in (0.0, 1.0)','True'),('values[0] in (0.0, 1.0)','(np.isclose(values[0],1.) or values[0]==0.)'),('return None','return 0. if values.size == 0 else None')]:
    check(s,'constant_target',old,new,t.test_target_and_initial_use_the_same_observations,False,False)
for old,new in [('obs_weights > 0.0','obs_weights > 1e-12'),('np.all(np.asarray(initial)[rows] == constant)','True'),('InitialFit(initial, initial_arms)','InitialFit(np.full_like(initial,constant), initial_arms)')]:
    check(s,'_fluctuate_node',old,new,t.test_target_and_initial_use_the_same_observations,False,False)
for old,new in [('fit.influence_curve_scaled - base.influence_curve_scaled','fit.influence_curve_scaled + base.influence_curve_scaled'),('node_carried((fit, 1.0), (base, -1.0))','node_carried((fit, 1.0))')]:
    check('longitudinal.estimator','_estimates',old,new,t.test_exact_law,t.LTMLE,'a')
check(s,'boundary_loadings','np.unique(units[rows]).size','np.sum(rows)',t.test_saved_consumers,t.LTMLE)
check(s,'constant_nodes','step.pseudo_outcome if step.regression_target is None else step.regression_target','step.pseudo_outcome',t.test_folds_and_saved_steps,t.LTMLE)
check(s,'_fluctuate_node_bounded','obs_weights=obs_weights','obs_weights=np.ones_like(obs_weights)',t.test_target_and_initial_use_the_same_observations,True,True)
print('survived',failures)
assert not failures
