"""X43 mechanism_targeting pilot: law P with the mechanism tilted by lambda = 2/sqrt(n).

Usage: PYTHONPATH=src:. python pilot_mt.py OUT.csv.gz N DRAWS [FIRST]
Seeds: SeedSequence([4343, 10, n, draw]); no declared stream reads them.
"""
from __future__ import annotations
import math, sys, time, warnings
from multiprocessing import Pool
import numpy as np, pandas as pd
from tests import discrete_law_categorical_ipsi_point as L
from tests.studies import categorical_incremental_common as C
from tests.studies.intervention_study_helpers import incremental_estimates

def one(job):
    n, i = job
    frame = L.sample(L.LAW_P, n, int(np.random.SeedSequence([4343, 10, n, i]).generate_state(1)[0]), strata=True)
    learner = C.TiltedFrequencies(C.MECHANISM_TILT / math.sqrt(n))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t = time.perf_counter()
        r = C.fit_point(frame.drop(columns="V"), cross_fit=True, treatment_learner=learner)
        s1 = time.perf_counter() - t
        t = time.perf_counter()
        st = C.fit_point(frame, cross_fit=True, strata=True, treatment_learner=learner)
        s2 = time.perf_counter() - t
    truth = L.truth(L.LAW_P, L.GATED); strat = L.truth(L.stratum_law(L.LAW_P, 1), L.GATED)
    name = C.stratum_name(L.GATED, 1)
    def row(config, est, se, t, s):
        return dict(config=config, n=n, draw=i, estimand=L.GATED, truth=t, estimate=est, std_error=se,
                    covered=int(abs(est - t) <= 1.959964 * se), seconds=s)
    return [row("targeted", float(r[L.GATED].psi), float(r[L.GATED].std_error), truth, s1) | {"movement": C.mechanism_movement(r)},
            row("outcome_only", float(incremental_estimates(r, targeted_outcome=True)[L.GATED]), float(r[L.GATED].std_error), truth, 0.0),
            row("stratified_targeted", float(st[name].psi), float(st[name].std_error), strat, s2)]

if __name__ == "__main__":
    out, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    t0 = time.time()
    with Pool(2) as pool:
        res = pool.map(one, [(n, i) for i in range(first, first + draws)], chunksize=8)
    pd.DataFrame([r for rows in res for r in rows]).to_csv(out, index=False)
    print(f"done {draws} draws in {time.time()-t0:.0f} s wall", flush=True)
