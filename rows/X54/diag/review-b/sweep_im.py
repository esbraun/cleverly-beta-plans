import sys, warnings
sys.path.insert(0,'/home/user/x54-b')
warnings.simplefilter('ignore')
from tests.unit.test_boundary_node_variance import _frame, _fit
from tests.unit._capability_sweep_support import sweep, sweep_arguments, ran
from cleverly.longitudinal.estimator import boundary_node_parameters
for label, data in [('iterated', _frame(quiet={1:(2,)})), ('iterated_clustered', _frame(n=120, quiet={1:(2,)}, cluster_size=10))]:
    r=_fit(data)
    print(label, boundary_node_parameters(r)[:3])
    print(' problems', sweep(r))
    print(' ran', sorted(ran(r, sweep_arguments(r))))
