"""X171 p20: one calibration cell of the walk price (F5 plan section 7).

python <plans>/rows/X171/probes/p20_walk_calibrate.py <n> <out.json> [max_memory_bytes|0|zero] [n_jobs] [repeats]
``zero`` keeps no block between passes (the fit's test seam ``forced``), in the price and the fits.
Law CT (sample_ct, seed 20261210), the registered default engine (always, never), no extra
covariates. Prices the fit with ``planned_fits`` (the serial walk range, its cells, the kept
share), then fits ``repeats`` times (default 3, all kept; the brief reads the median) and records each run's wall, the nuisance phase's wall (``_fit_cap``)
and the walk's wall (the rest). Run from a cleverly-tmle checkout at the brief's commit with
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1.
"""
import json, os, sys, time, warnings

sys.path.insert(0, os.getcwd())
from tests.studies import continuous_time_longitudinal as study
from tests.studies import continuous_time_longitudinal_law as laws
from cleverly.survival import longitudinal as L

n, out = int(sys.argv[1]), sys.argv[2]
arg = sys.argv[3] if len(sys.argv) > 3 else "0"
zero = arg == "zero"
budget = int(float(arg)) if not zero and float(arg) > 0 else None
jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 1
repeats = int(sys.argv[5]) if len(sys.argv) > 5 else 3
frame = laws.sample_ct(n, 20261210)
est = study.engine(("always", "never"))
est.n_jobs = jobs
if budget:
    est.max_memory_bytes = budget

if zero:
    init = L._Fit.__init__
    def keep_none(self, *a, **k):
        init(self, *a, **k)
        self.forced = (0,)
    L._Fit.__init__ = keep_none

nuisance = [0.0]
original = L._Fit._fit_cap
def timed(self, cap):
    start = time.perf_counter()
    try:
        return original(self, cap)
    finally:
        nuisance[0] += time.perf_counter() - start
L._Fit._fit_cap = timed

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    plan = est.planned_fits(frame, **laws.COLUMNS)
walk = plan.walk
priced = {
    "cells": int(sum(row.cells for row in walk)),
    "core_seconds": [sum(row.core_seconds[i] for row in walk) for i in range(3)],
    "serial_wall_hours": plan.serial_wall_hours,
    "kept_share": [getattr(row, "kept_share", None) for row in walk][:3],
    "predicted_peak_bytes": getattr(plan, "predicted_peak_bytes", None),
}
runs = []
for _ in range(repeats):
    nuisance[0] = 0.0
    start = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = est.fit(frame, **laws.COLUMNS)
    wall = time.perf_counter() - start
    runs.append({"wall_s": wall, "nuisance_s": nuisance[0], "walk_s": wall - nuisance[0]})
    del result
walks = sorted(r["walk_s"] for r in runs)
json.dump({"n": n, "budget": "zero" if zero else budget, "n_jobs": jobs, "priced": priced, "runs": runs,
           "median_walk_s": walks[len(walks) // 2]}, open(out, "w"), indent=1, default=float)
print(out, [round(r["walk_s"], 1) for r in runs], priced["core_seconds"])
