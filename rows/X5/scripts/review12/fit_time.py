"""Review 12: CPU time of one cross-fitted n = 2000 truth-cell fit under rev 8.5's learners.

Run against an export of cleverly-tmle c139caff0 with the in-progress step-5 module
tests/studies/_mediation_static_law.py (TruePseudoRegression) copied over it.
Usage: PYTHONPATH=<export>/src:<export> fit_time.py [draws]"""
import sys
import time

import tests.studies._mediation_static_law as law

draws = int(sys.argv[1]) if len(sys.argv) > 1 else 3
for name in ("S", "S0"):
    L = law.LAWS[name]
    for rep in range(draws):
        data = law.mediation_data(L, L.draw(2000, 9100 + rep))
        est = law.engine(L, "truth", seed=rep)
        t = time.process_time()
        est.fit(data)
        print(f"{name} draw {rep}: {time.process_time() - t:6.2f} CPU-s", flush=True)
