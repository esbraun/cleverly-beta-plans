"""X171 p19: the coarsening gap on the registered law (F5 plan section 4, a doc number).

python <plans>/rows/X171/probes/p19_coarsen_gap.py <resolution|0> <out.json> [n]
Fits the default cross-fitted fit (always, never) on one sample_ct draw at n = 4,000, either
uncoarsened (resolution 0) or with resolution=h, and writes every risk and difference with its
SE, the law's continuous-time truth, the wall time and the coarsening counts.
Run from a cleverly-tmle checkout at the fix branch.
"""
import json, os, sys, time, warnings

sys.path.insert(0, os.getcwd())
from tests.studies import continuous_time_longitudinal as study
from tests.studies import continuous_time_longitudinal_law as laws

h = float(sys.argv[1])
out = sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
frame = laws.sample_ct(n, 20261219)
est = study.engine(("always", "never"))
start = time.perf_counter()
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    result = est.fit(frame, **laws.COLUMNS, **({"resolution": h} if h > 0 else {}))
wall = time.perf_counter() - start
record = result.to_dict()["record"]
truth = laws.TRUTHS["ct"]
rows = {
    name: {"psi": e.psi, "se": e.std_error, "truth": truth.get(name)}
    for name, e in result.estimates.items()
}
json.dump(
    {
        "n": n, "resolution": h or None, "wall_seconds": wall, "estimates": rows,
        "dropped_visits": record.get("dropped_visits"),
        "treatment_changes": record.get("treatment_changes"),
        "grid": record.get("grid_size", record.get("grid_times")),
        "warnings": sorted({str(w.message)[:160] for w in caught}),
    },
    open(out, "w"), indent=1, default=float,
)
print(out, round(wall, 1))
