"""Scale the smoke's property rows to the declared counts and measure memory and parquet size."""
import resource, sys, time, numpy as np, pandas as pd
from pathlib import Path
from tests.studies.evidence.manifest import write_rows
from tests.studies import mediation_static_properties as p
smoke = pd.read_parquet(sys.argv[1])
keys = p.payloads()
# rows per draw by (property, cell): smoke holds `requested_replicates` draws per cell
per = smoke.groupby(["property", "cell"]).size() / 2
cap = p.payloads(cap=2)
import collections
full_draws = collections.Counter((k[0][0], k[0][1], k[0][2]) for k in keys)
print("draws", len(keys))
# requested replicates per cell in full run: take from smoke's requested==2 mapping via groups
# approximate: each cell's full count = declared requested (use payload key field 5)
req = {}
for k in keys:
    g, law, cell, r, n, R, *_ = k[0]
    req[(g, law, cell, n)] = R
# Build synthetic rows: every smoke cell replicated to its full R. Map smoke cell -> R by
# scanning keys' rows is study-specific; use the role/property heuristic: R of the group.
R_of = {"interval_calibration": 8000, "calibration_reading": 8000, "mediation_robustness": 2000,
        "mediation_robustness_reading": 2000, "targeting_necessity": 2000, "submodel_witness": 2000,
        "root_n_and_efficiency": 1000, "type_i_error": 1000, "power": 1000}
frames = []
rng = np.random.default_rng(0)
for (prop, cell), sub in smoke.groupby(["property", "cell"]):
    R = R_of[prop]
    base = sub.iloc[[0]]
    f = base.loc[base.index.repeat(R)].reset_index(drop=True)
    f["replicate"] = np.arange(R)
    f["requested_replicates"] = R
    f["estimate"] = f["estimate"] + rng.normal(0, 0.02, R)
    f["std_error"] = f["std_error"] * rng.lognormal(0, 0.2, R)
    f["covered"] = rng.integers(0, 2, R)
    frames.append(f)
rows = pd.concat(frames, ignore_index=True)
print("rows", len(rows), "frame MB", round(rows.memory_usage(deep=True).sum() / 2**20))
t = time.time()
records = rows.to_dict("records")
print("as dicts maxrss MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
back = pd.DataFrame(records)
del records
out = Path(sys.argv[2]); out.mkdir(exist_ok=True)
write_rows(back, out / "property-replicates.parquet")
print("parquet MB", round((out / "property-replicates.parquet").stat().st_size / 2**20, 1), "s", round(time.time() - t, 1))
print("maxrss MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
# The post-fit summary at the declared counts: time and peak memory.
t = time.time()
summary = p.summarize_properties(back)
print("summary rows", len(summary), "s", round(time.time() - t, 1),
      "maxrss MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
