"""Smoke pass: per-cell timing and sanity of the X20 study cells (not a repo file)."""

import json
import sys
import time
import warnings

import numpy as np
import pandas as pd

from tests.studies import canonical_full_refit_bootstrap as study
from tests.studies import full_refit_bootstrap_properties as props
from cleverly.utils.parallel import map_parallel

warnings.simplefilter("ignore")
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 1
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 1
OUT = sys.argv[3] if len(sys.argv) > 3 else "C:/Users/erics/Documents/Projects/cleverly-beta-plans/x20_smoke.json"


def timed(payload):
    group, replicate = payload
    start = time.perf_counter()
    rows = props._measure(group, replicate)
    return group, time.perf_counter() - start, rows


payloads = props.payloads(REPS)
t0 = time.perf_counter()
results = map_parallel(timed, payloads, n_jobs=JOBS)
wall = time.perf_counter() - t0
per = {}
rows = []
for group, seconds, out in results:
    per.setdefault(group, []).append(seconds)
    rows.extend(out)
timing = {label: float(np.mean(v)) for label, v in per.items()}
frame = pd.DataFrame(rows)
budget = study.budget_core_seconds(timing)
summary = frame.groupby("cell").agg(
    est=("estimate", "mean"), truth=("truth", "mean"), se=("std_error", "mean"),
    cov=("covered", "mean"), failed=("bootstrap_failed", "mean"),
)
print(summary.to_string())
print(json.dumps(timing, indent=1))
total = sum(budget.values())
print("core-seconds", round(total), "wall hours on 16 cores", round(total / 16 / 3600, 2), "smoke wall", round(wall))
json.dump({"timing": timing, "budget": budget, "total": total, "reps": REPS}, open(OUT, "w"), indent=1)
