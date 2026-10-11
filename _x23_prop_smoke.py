"""X23 property smoke: two replications per cell, single process; time each cell type."""

import collections
import json
import sys
import time
import warnings

import pandas as pd

from tests.studies import composite_drtmle_properties as p

warnings.simplefilter("ignore")
budget = int(sys.argv[1]) if len(sys.argv) > 1 else 2
times = collections.defaultdict(list)
rows = []
for (payload,) in p._payloads(budget):
    start = time.perf_counter()
    rows.extend(p._fit_replication(payload))
    elapsed = time.perf_counter() - start
    key = f"{payload[0]}/{payload[1]}/{payload[6]}/n={payload[3]}"
    times[key].append(elapsed)
frame = pd.DataFrame(rows)
print(frame.groupby(["property", "cell"]).size().to_string())
cost = {}
total = 0.0
for key, values in times.items():
    mean = sum(values) / len(values)
    property_name, cell, configuration, size = key.split("/")
    requested = next(
        reps for name, c, n, reps, conf in p._specs()
        if name == property_name and c == cell and conf == configuration
    )
    cost[key] = (round(mean, 2), requested, round(mean * requested / 3600, 2))
    total += mean * requested / 3600
for key, value in sorted(cost.items()):
    print(key, "s/fit", value[0], "reps", value[1], "CPU-h", value[2])
print("property CPU-h total", round(total, 1))
json.dump({k: list(v) for k, v in cost.items()}, open("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x23_prop_cost.json", "w"), indent=1)
try:
    controls = p.calibration_controls(
        frame, p.STUDY, labels=("ate",), efficiency_bounds={"ate": p.EFFICIENCY_SD},
        calibration_n=p.CALIBRATION_N, shrunken_se_factor=p.SHRUNKEN_SE_FACTOR, critical=p.CRITICAL,
    )
    summary = p.summarize_properties(pd.concat([frame, controls], ignore_index=True))
    print(summary[["property", "cell", "role", "passed"]].to_string())
except Exception as error:  # noqa: BLE001
    import traceback

    traceback.print_exc()
    print("summarize failed:", type(error).__name__, error)
