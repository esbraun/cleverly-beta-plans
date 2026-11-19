import sys, warnings
sys.path.insert(0,'/home/user/x54-b'); warnings.simplefilter('ignore')
from tests.unit.test_boundary_node_variance import _frame, _fit
data=_frame(full={1:(2,)}); r=_fit(data, horizons=[1,2])
for k in ["risk_regimen[treated @ t=2]","risk_regimen[control @ t=2]","ate_regimen[control vs treated @ t=2]"]:
    e=r[k]; print(k, e.psi, e.inference, e.supplies_inference, e.node is not None)
