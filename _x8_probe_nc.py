import warnings; warnings.simplefilter("ignore")
import numpy as np
from cleverly.estimators import TMLE
from tests.unit import _stratified_alternating_support as s
f = s.frame(2000)
for est in [("ey_obs",), ("ey","ate","par","ey_obs"), ("par","paf")]:
    try:
        r = TMLE(estimands=est, **s.settings()).fit(f, outcome="Yobs", treatment="A", covariates=["W","V"], delta="Delta", strata=["V"]).single()
        print(est, {k: round(e.psi,4) for k,e in r.estimates.items()})
        print("  flucts", {g: fl.epsilon.shape for g, fl in r.fluctuations.items()})
    except Exception as e:
        import traceback; traceback.print_exc(limit=-4)
