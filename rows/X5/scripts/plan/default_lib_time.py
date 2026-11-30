"""Plan rev 8.5: CPU time of one MediationTMLE fit with the package default learners on law S.

Every learner slot left empty takes the default SuperLearner (histogram gradient boosting, random
forest, lasso; 5 inner folds). Compared with the study's correctly specified learners and the
study's spline h/r on the same draws, n = 2000, cross-fitted as the study fits.
Usage: PYTHONPATH=<cleverly-tmle export> default_lib_time.py [draws]"""
import sys
import time

import tests.studies._mediation_static_law as law
from cleverly.estimators.mediation import MediationTMLE

draws = int(sys.argv[1]) if len(sys.argv) > 1 else 2
L = law.LAWS["S"]
for rep in range(draws):
    frame = L.draw(2000, 9100 + rep)
    data = law.mediation_data(L, frame)
    for arm in ("correct", "spline", "default"):
        if arm == "default":
            est = MediationTMLE(functional="interventional" if L.has_z else "natural", cross_fit=True, n_folds=law.N_FOLDS,
                                g_bounds=law.BOUND, random_state=rep)
        else:
            est = law.engine(L, "truth", seed=rep, hr=arm)
        t = time.process_time()
        res = est.fit(data)
        print(f"draw {rep} {arm:8s}: {time.process_time() - t:7.2f} CPU-s", flush=True)
