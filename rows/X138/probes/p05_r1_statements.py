"""X138 p05: the cost statement at R1 on the routes of X163-F10, X157 and X168 (plan.md, "Checks").

Usage (from the plans repo root, cleverly-tmle's venv, BLAS at one thread):
    python rows/X138/probes/p05_r1_statements.py

Builds each route's R1 data (100k x 100) with the audit harness and the default library
(learner "default"), calls the route's ``planned_fits`` only (no fit), and prints the
priced default core-hours, how long the plan step took, and whether the low end is above the
5 core-hours the timed-out cells imply (each ran every library on one thread for 5 h).
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import json
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HARNESS = ROOT / "external-review" / "library-audit-2026-12-06"
sys.path.insert(0, str(HARNESS))

from harness import data as datamod  # noqa: E402
from harness import learners as learnmod  # noqa: E402
from harness import routes as routemod  # noqa: E402

ROUTES = [
    ("X163-F10 LTMLE", "rows/X163/probes/ltmle_route.py:build",
     {"family": "longitudinal", "categorical": "codes"}, {}),
    ("X157 IPSI", "rows/X157/probes/ipsi_route.py:build",
     {"family": "longitudinal", "categorical": "codes"}, {}),
    ("X168 discrete survival", "external-review/library-audit-2026-12-06/evidence/X168/probes/survival_route.py:build",
     {"family": "discrete_survival", "categorical": "codes", "n_truth": 100000},
     {"model": "iterated_mean"}),
]


def main() -> None:
    out = []
    for name, route, data_spec, options in ROUTES:
        spec = dict(data_spec)
        family = spec.pop("family")
        frame, truth = datamod.make(family, n=100_000, p=100, **spec)
        truth_name = learnmod.register_truth(name, frame, truth)
        learners = learnmod.learner_set("default", truth=truth_name, seed=0, instrumented=False)
        ctx = routemod.Context(frame=frame, truth=truth, learners=learners, options=options)
        build = routemod.resolve(route, str(ROOT))
        workload = build(ctx)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            t0 = time.perf_counter()
            plan = workload.plan()
            seconds = time.perf_counter() - t0
        hours = plan.default_core_hours
        row = {
            "route": name,
            "plan_seconds": round(seconds, 2),
            "priced_fits": plan.priced_fits,
            "unpriced_fits": plan.unpriced_fits,
            "core_hours": None if hours is None else [round(h, 1) for h in hours],
            "extrapolated": plan.extrapolated,
            "low_above_5": None if hours is None else hours[1] > 5.0,
            "largest_member": plan.member_core_hours[:1],
        }
        out.append(row)
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
