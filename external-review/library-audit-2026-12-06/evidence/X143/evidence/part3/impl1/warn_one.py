"""One scale (1e152.8) where only the frozen copy warns; show the warnings and the error-filter outcome."""
import copy, warnings
import numpy as np
import tests.unit.test_balance_point_scale as t
from tests.unit.test_balance_point_scale import live, frozen
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = t._FITS["binary-ate"]()
cov0 = np.array(res.data.covariates[:, 0], copy=True)
sd = np.sqrt(np.mean((cov0 - cov0.mean())**2))
r = copy.deepcopy(res); c = r.data.covariates; c.setflags(write=True)
c[:, 0] = (cov0 - cov0.mean()) / sd * 10.0**152.8
for name, mod in (("live", live), ("frozen", frozen)):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mod.covariate_balance(r, draws=0)
    print(name, [(str(x.message), x.filename.split("/")[-1], x.lineno) for x in w])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        try:
            mod.covariate_balance(r, draws=0); print(name, "error filter: returns a table")
        except Exception as e:
            print(name, "error filter:", type(e).__name__, e)
