"""Run from the parent of both checkouts with the library and tests importable."""
from dataclasses import replace
import warnings
import numpy as np
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal.estimator import LTMLE
from tests.unit.test_longitudinal_parameter_names import OPTS, COLS

warnings.simplefilter("ignore")
key = "rmst_regimen[always vs never @ t=2]"

def fit(i=0, n=140, **kw):
    opts = dict(OPTS, n_folds=5, random_state=40491987, **kw)
    return LTMLE({"never": 0, "always": 1}, restricted_horizons=(2,), **opts).fit(
        make_longitudinal_survival(n=n, seed=40491988+i)[0], **COLS)

def convert(a, d):
    return LTMLE({"never": 0, "always": 1}, restricted_horizons=(2*d,),
                 **dict(OPTS, n_folds=5, random_state=40491987)).fit(
                     replace(a.data, time_grid=(d, 2*d)))

def show(x, d=1):
    return (x.interval_scale, x.components is not None, x.inference,
            np.round(d*np.array([x.psi, *x.plugin_interval]), 7).tolist())

if __name__ == "__main__":
    a = fit()
    print(show(a.estimates[key], 7), show(convert(a, 7).estimates[key]))
