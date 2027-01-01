"""Truncation replay at the fitted bound and at another one."""
from common import *
from cleverly.longitudinal.estimator import _refit_bound,_fitted_replay_matches
a=fit(); b=convert(a,7)
print('replay at the fitted bound',[_fitted_replay_matches(x,x.repeats[0],_refit_bound(x,x.repeats[0],x.config.g_bounds)) for x in (a,b)])
ra,rb=[_refit_bound(x,x.repeats[0],(.3,.7)) for x in (a,b)]
ea,eb=[r.estimates if hasattr(r,'estimates') else r for r in (ra,rb)]
if isinstance(ea,tuple): ea,eb=ea[0],eb[0]
kb=[k for k in eb if 'rmst' in k and ' vs ' in k][0]
cmp('replay (.3,.7)',ea[key],eb[kb],7)
