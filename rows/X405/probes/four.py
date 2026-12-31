"""Exercise the four-cluster registration at its own declared folds."""

import time

from cleverly.learners import crossfit
from tests.studies import few_cluster_arm_means_ltmle_properties as p
from tests.studies.fold_floor import few_folds_allowed

s = p.study
base = crossfit.MIN_SINGLE_SPLIT_FOLDS
normal = s.fit_estimates
for wrapped in [False, True]:
    if wrapped:
        s.fit_estimates = few_folds_allowed()(normal)
    for key in p.keys(1):
        if key[1] not in (4, 5):
            continue
        t = time.process_time()
        try:
            rows = p._fit_key(key, p._draw(key))
            print(wrapped, key, len(rows), rows[0]["estimate"], time.process_time() - t)
        except Exception as e:  # noqa: BLE001 - record the failure class
            print(wrapped, key, type(e).__name__, str(e)[:65])
        assert crossfit.MIN_SINGLE_SPLIT_FOLDS == base
