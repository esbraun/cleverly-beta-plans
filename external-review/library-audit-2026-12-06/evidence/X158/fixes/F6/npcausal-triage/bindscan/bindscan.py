"""Score-weight cap binding counts on the X158-F6 acceptance cells' committed seeds.

python bindscan.py <reps_per_cell> <out.jsonl>
Fits each cell's first <reps> seeds at the working tree (cap on); a fit where the cap binds is
refitted with the cap off, and both pairs' psi/SE/coverage are recorded.
"""
import os, sys, json, warnings
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
ACC = "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance"
sys.path.insert(0, ACC)
from multiprocessing import Pool
import numpy as np
import driver
import truths as T
from law import CELLS
import cleverly.estimators.dose_response as M
from cleverly.estimators import DoseResponseTMLE
from cleverly.exceptions import DataError
from cleverly.learners.density import bin_edges, default_density_bins

REAL = M.cap_score_weight


def fit(cell, seed, cap):
    M.cap_score_weight = REAL if cap else (lambda h, w, share=1.0: (h, 0))
    frame = cell.sample(seed)
    a = frame["A"].to_numpy()
    curve = cell.curve()
    edges = bin_edges(a, default_density_bins(cell.n))
    q, g = driver._learners(cell, edges, None)
    est = DoseResponseTMLE(curve, outcome_learner=q, treatment_learner=g,
                           fluctuation=cell.fluctuation, random_state=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = est.fit(frame, outcome="Y", treatment="A", covariates=cell.covariates(),
                      strata=["V"] if cell.strata else None)
    out = {}
    for s in res.pair_support:
        e = res.estimate(s.bandwidth, s.dose, stratum=s.stratum) if s.stratum else res.estimate(s.bandwidth, s.dose)
        lo, hi = e.plugin_interval
        t = T.truth(cell.name, s.bandwidth, s.dose, s.stratum)
        out[(s.bandwidth, s.dose, s.stratum)] = dict(
            psi=e.psi, se=e.std_error, cov=bool(lo <= t <= hi), kish=s.kish,
            below=bool(s.below_floor), capped=s.capped_rows)
    return out


def job(arg):
    name, seed = arg
    cell = CELLS[name]
    try:
        on = fit(cell, seed, True)
    except DataError as ex:
        return [dict(cell=name, seed=seed, refused=repr(ex)[:80])]
    bind = any(v["capped"] for v in on.values())
    off = fit(cell, seed, False) if bind else None
    rows = []
    for k, v in on.items():
        r = dict(cell=name, seed=seed, h=k[0], a0=k[1], stratum=k[2], **v)
        if off is not None and v["capped"]:
            o = off[k]
            r.update(psi_off=o["psi"], se_off=o["se"], cov_off=o["cov"])
        rows.append(r)
    return rows


if __name__ == "__main__":
    reps, path = int(sys.argv[1]), sys.argv[2]
    jobs = [(n, c.first_seed + r) for r in range(reps) for n, c in CELLS.items()]
    with Pool(4) as pool, open(path, "w") as fh:
        for rows in pool.imap_unordered(job, jobs):
            for r in rows:
                fh.write(json.dumps(r) + "\n")
            fh.flush()
