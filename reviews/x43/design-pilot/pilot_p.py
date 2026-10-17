"""X43 design pilot, family P (point TMLE on law P, P0, Pw).

Run from the x43-study worktree:
  PYTHONPATH=src:. python <this> OUT.csv.gz [rungs...]
Seeds come from SeedSequence([4343, tag, n, draw]); no declared stream reads them.
Each row: one fit configuration on one draw, with estimate, SE, truth, covered, and the
wall-clock seconds of the fit.
"""
from __future__ import annotations
import sys, time, warnings
from multiprocessing import Pool
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier, DummyRegressor
from tests import discrete_law_categorical_ipsi_point as L
from tests.studies import categorical_incremental_common as C

DRAWS = 400
TAGS = {"P": 1, "P0": 2, "Pw": 3}

def seed(tag, n, i):
    return int(np.random.SeedSequence([4343, tag, n, i]).generate_state(1)[0])

def rows_of(result, names, truths, config, n, i, seconds, extra=None):
    out = []
    for name in names:
        e = result[name]
        lo, hi = e.ci
        t = truths[name]
        row = dict(config=config, n=n, draw=i, estimand=name, truth=t, estimate=float(e.psi),
                   std_error=float(e.std_error), covered=int(lo <= t <= hi), seconds=seconds)
        if extra:
            row.update(extra)
        out.append(row)
    return out

def one(job):
    lawname, n, i = job
    law = L.LAWS[lawname]
    frame = L.sample(law, n, seed(TAGS[lawname], n, i), strata=True)
    plain = frame.drop(columns="V")
    names = L.MEANS + L.CONTRASTS
    truths = {name: L.truth(law, name) for name in names}
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if lawname != "P":
            t = time.perf_counter(); r = C.fit_point(plain, cross_fit=True); s = time.perf_counter() - t
            return rows_of(r, [L.GATED], truths, f"crossfit_{lawname}", n, i, s)
        for cf in (False, True):
            t = time.perf_counter(); r = C.fit_point(plain, cross_fit=cf); s = time.perf_counter() - t
            config = "crossfit" if cf else "in_sample"
            out += rows_of(r, names, truths, config, n, i, s, {"movement": C.mechanism_movement(r)})
            if cf:
                full = C.mechanism_terms(r, L.GATED)
                blip = C.mechanism_terms(r, L.GATED, levels=(0, 1))
                for label, term in (("dropped", full), ("blip", full - blip)):
                    out.append(dict(config=f"necessity_{label}", n=n, draw=i, estimand=L.GATED,
                                    truth=truths[L.GATED], estimate=float(r[L.GATED].psi),
                                    std_error=C.standard_error_without(r, L.GATED, term),
                                    covered=np.nan, seconds=0.0))
        t = time.perf_counter(); r = C.fit_point(plain, cross_fit=True, known=True); s = time.perf_counter() - t
        out += rows_of(r, [L.GATED], truths, "known", n, i, s)
        t = time.perf_counter(); r = C.fit_point(frame, cross_fit=True, strata=True); s = time.perf_counter() - t
        sname = C.stratum_name(L.GATED, 1)
        out += rows_of(r, [sname], {sname: L.truth(L.stratum_law(law, 1), L.GATED)}, "stratified", n, i, s)
        t = time.perf_counter(); r = C.fit_point(plain, cross_fit=True, outcome_learner=DummyRegressor()); s = time.perf_counter() - t
        out += rows_of(r, list(L.CONTRASTS), truths, "outcome_constant", n, i, s)
        t = time.perf_counter(); r = C.fit_point(plain, cross_fit=True, treatment_learner=DummyClassifier(strategy="prior")); s = time.perf_counter() - t
        out += rows_of(r, list(L.CONTRASTS), truths, "mechanism_constant", n, i, s)
    return out

if __name__ == "__main__":
    out_path = sys.argv[1]
    rungs = [int(x) for x in sys.argv[2:]] or [1000, 2000, 4000, 8000, 16000]
    jobs = [("P", n, i) for n in rungs for i in range(DRAWS)]
    if 4000 in rungs:
        jobs += [(law, 4000, i) for law in ("P0", "Pw") for i in range(DRAWS)]
    t0 = time.time()
    with Pool(2) as pool:
        results = pool.map(one, jobs, chunksize=4)
    frame = pd.DataFrame([row for rows in results for row in rows])
    frame.to_csv(out_path, index=False)
    print(f"done {len(jobs)} jobs in {time.time()-t0:.0f} s wall", flush=True)
