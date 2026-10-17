"""X43 calibration pilot, family P: the four gated point cells at one size, many draws.

The 400-draw rung pilot leaves the arm-pooled predictive rule dominated by pilot noise, so
this pilot reads the calibration cells only (cross-fitted, known mechanism, stratified),
plus the two necessity curves that share the cross-fitted fit.
Seeds: SeedSequence([4343, 4, n, draw]); no declared stream reads them.
Usage: PYTHONPATH=src:. python pilot_cal_p.py OUT.csv.gz N DRAWS [FIRST]
"""
from __future__ import annotations
import sys, time, warnings
from multiprocessing import Pool
import numpy as np, pandas as pd
from tests import discrete_law_categorical_ipsi_point as L
from tests.studies import categorical_incremental_common as C

def seed(n, i):
    return int(np.random.SeedSequence([4343, 4, n, i]).generate_state(1)[0])

def row(config, n, i, name, truth, est, se, seconds):
    return dict(config=config, n=n, draw=i, estimand=name, truth=truth, estimate=est,
                std_error=se, covered=int(abs(est - truth) <= 1.959964 * se), seconds=seconds)

def one(job):
    n, i = job
    law = L.LAW_P
    frame = L.sample(law, n, seed(n, i), strata=True)
    plain = frame.drop(columns="V")
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t = time.perf_counter(); r = C.fit_point(plain, cross_fit=True); s = time.perf_counter() - t
        for name in L.CONTRASTS:
            e = r[name]
            out.append(row("crossfit", n, i, name, L.truth(law, name), float(e.psi), float(e.std_error), s) | {"movement": C.mechanism_movement(r)})
        full = C.mechanism_terms(r, L.GATED)
        blip = C.mechanism_terms(r, L.GATED, levels=(0, 1))
        for label, term in (("dropped", full), ("blip", full - blip)):
            out.append(row(f"necessity_{label}", n, i, L.GATED, L.truth(law, L.GATED), float(r[L.GATED].psi),
                           C.standard_error_without(r, L.GATED, term), 0.0))
        t = time.perf_counter(); r = C.fit_point(plain, cross_fit=True, known=True); s = time.perf_counter() - t
        e = r[L.GATED]
        out.append(row("known", n, i, L.GATED, L.truth(law, L.GATED), float(e.psi), float(e.std_error), s))
        t = time.perf_counter(); r = C.fit_point(frame, cross_fit=True, strata=True); s = time.perf_counter() - t
        name = C.stratum_name(L.GATED, 1)
        e = r[name]
        out.append(row("stratified", n, i, name, L.truth(L.stratum_law(law, 1), L.GATED), float(e.psi), float(e.std_error), s))
    return out

if __name__ == "__main__":
    out_path, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    t0 = time.time()
    with Pool(2) as pool:
        results = pool.map(one, [(n, i) for i in range(first, first + draws)], chunksize=8)
    pd.DataFrame([r for rows in results for r in rows]).to_csv(out_path, index=False)
    print(f"done {draws} draws at n={n} in {time.time()-t0:.0f} s wall", flush=True)
