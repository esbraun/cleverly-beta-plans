"""Write the plan-9z.md section 3 ladder's cell specs into ``specs/`` (one JSON per cell)."""

import json
from pathlib import Path

ROUTE = "../../rows/X142/9z-measurements/phase_routes.py:"
HERE = Path(__file__).parent / "specs"


def cell(cell_id, route, n, p=100, bins=17, learner="L0", **options):
    route_options = {"density_bins": bins} if bins else {}
    route_options.update(options)
    return {
        "cell_id": cell_id,
        "route": ROUTE + route,
        "data": {"family": "point", "n": n, "p": p, "treatment": "continuous", "outcome": "binary"},
        "learner": learner,
        "repeats": 0,
        "route_options": route_options,
        "wall_budget_s": 18000 if learner == "L1" else 10800,
    }


cells = []
for size, n in (("10", 10_000), ("30", 30_000), ("100", 100_000)):
    for short, route in (("c", "curve"), ("m", "msm")):
        cells.append(cell(f"Z-{short}{size}-b17", route, n))
        cells.append(cell(f"Z-{short}{size}", route, n, bins=None))
cells.append(cell("Z-m100-p20-b17", "msm", 100_000, p=20))
cells.append(cell("Z-c100-p20-b17", "curve", 100_000, p=20))
for mib in (16, 64, 256):
    cells.append(cell(f"Z-chunk-{mib}", "curve", 10_000, chunk_bytes=mib << 20))
# R1 last (plan section 7).
cells.append(cell("Z-c100-b17-R1", "curve", 100_000, learner="L1"))
cells.append(cell("Z-m100-b17-R1", "msm", 100_000, learner="L1"))

HERE.mkdir(exist_ok=True)
for order, spec in enumerate(cells):
    (HERE / f"{order:02d}-{spec['cell_id']}.json").write_text(json.dumps(spec) + "\n")
print(len(cells), "specs")
