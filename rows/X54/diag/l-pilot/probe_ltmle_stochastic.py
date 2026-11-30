"""Plan rev 2 (M1): a known stochastic node regimen on a clustered cross-fitted and in-sample LTMLE at 8 clusters, with status.

Run from a checkout of cleverly-tmle 69f2ff1e7 with PYTHONPATH=src:. ; one process, seconds.
"""
import warnings
warnings.simplefilter("ignore")
import numpy as np
from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen, LTMLE
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies.clustered_crossfit_ltmle import ID, NODES

print("regimens", dict(xl.REGIMENS))


def density(frame):
    return np.column_stack([np.full(len(frame), 0.3), np.full(len(frame), 0.7)])


J = 8
frame = xl.draw("equal40", J, 3)[0]
for n_folds in (None, 1):
    est = xl.subject(J) if n_folds is None else xl.subject(J, n_folds=1)
    plans = dict(est.regimens)
    plans["mix"] = DynamicRegimen("mix", (Stochastic(density, "q", density_kind="known"), Stochastic(density, "q", density_kind="known")))
    est.regimens = plans
    try:
        result = est.fit(frame, outcome="Y", id=ID, **NODES)
        print("cross-fitted" if n_folds is None else "in-sample", {k: v.inference for k, v in result.estimates.items()})
    except Exception as error:
        print("REFUSED", type(error).__name__, str(error)[:300])
