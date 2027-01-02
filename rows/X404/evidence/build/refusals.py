"""Exercise the existing refusal boundaries independent of scaled inference."""
import warnings
from dataclasses import replace
from cleverly.longitudinal.estimator import _refit_bound
import sys
sys.argv=['options.py','setup-only']
from options import data,opts,plans,strata,LTMLE
for name,container,settings in (
    ('repeats',data,dict(n_bootstrap=4,repeats=3)),
    ('design',strata(),dict(n_folds=1,n_bootstrap=4)),
    ('hazard',data,dict(survival_model='hazard',targeting='one_step'))):
    for d in (1,7):
        try:
            r=LTMLE(plans,restricted_horizons=(2*d,),**(opts|settings)).fit(replace(container,time_grid=tuple(d*i for i in range(1,container.n_times+1))))
            _refit_bound(r,r.repeats[0],r.config.g_bounds)
        except ValueError as e:
            print(name,d,type(e).__name__,str(e))
        else:
            raise AssertionError(name)
