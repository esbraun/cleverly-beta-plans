import sys, warnings
sys.path.insert(0,'/home/user/x54-b')
from tests.unit.test_boundary_node_variance import _frame, _fit
data=_frame(quiet={1:(2,)})
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    try:
        r=_fit(data, n_bootstrap=19, bootstrap_interval='percentile')
        e=r['risk_regimen[treated @ t=2]']
        print('node',e.node is not None,'inference',e.inference,'ci',e.ci,'plugin_ci',e.plugin_interval, 'boot', getattr(e,'bootstrap',None) and type(e.bootstrap).__name__)
        print([a for a in dir(e) if 'boot' in a])
    except Exception as ex: print(type(ex).__name__, str(ex)[:400])
print({str(x.category.__name__) for x in w})
for x in w:
    if 'boot' in str(x.message).lower(): print(str(x.message)[:300])
b=e.bootstrap
print({k:getattr(b,k) for k in dir(b) if not k.startswith('_') and not callable(getattr(b,k))})
print(r.summary())
