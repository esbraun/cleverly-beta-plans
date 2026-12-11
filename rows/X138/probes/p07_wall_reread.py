"""X138 p07: re-read the p04 witnesses' wall times against the stated wall bound (deviation 8).

Usage (from the plans repo root, cleverly-tmle's venv at the part A PR head):
    python rows/X138/probes/p07_wall_reread.py rows/X138/probes/p04-results.jsonl

p04 judged the wall time against point / cores to point. Under plan.md deviation 8 the warning
states the wall time from the CPU range's low end, spread member by member over the cores each
learner may use (``best_wall_hours(..., end="low")``), to the range's high end on one thread.
This probe re-plans each witness (no fit, the same data, seeds and thread settings as p04,
BLAS and OpenMP at one thread) and reads p04's measured wall seconds against that bound. The
CPU check (within 1.5x of the point) is p04's and is not re-read. On one thread the upper end
is implied by the CPU check; the lower end and the threaded witnesses are the part it adds.
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import json
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import p04_witnesses as p04  # noqa: E402


def main() -> None:
    from cleverly._cost_check import best_wall_hours, fit_cores

    measured = {
        row["witness"]: row
        for row in map(json.loads, Path(sys.argv[1]).read_text().splitlines())
        if "wall_s" in row
    }
    for name, (route, data_spec, options, runtime) in p04.WITNESSES.items():
        if name not in measured:
            print(json.dumps({"witness": name, "status": "no p04 measurement"}), flush=True)
            continue
        spec = dict(data_spec)
        family = spec.pop("family")
        frame, truth = p04.datamod.make(family, **spec)
        truth_name = p04.learnmod.register_truth(name, frame, truth)
        learners = p04.learnmod.learner_set("default", truth=truth_name, seed=0, instrumented=False)
        ctx = p04.routemod.Context(frame=frame, truth=truth, learners=learners, options=options,
                                   n_jobs=runtime.get("n_jobs", 1))
        workload = p04.routemod.resolve(route, str(p04.ROOT))(ctx)
        threads = runtime.get("threads_per_fit")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            plan = workload.plan() if threads is None else p04._with_threads(workload.plan, threads)

        class _Engine:  # the settings the check reads
            threads_per_fit = threads
            n_jobs = runtime.get("n_jobs", 1)

        cores = fit_cores(_Engine())
        lower = best_wall_hours(plan, _Engine(), cores, end="low") * 3600
        upper = plan.default_core_hours[2] * 3600
        wall = measured[name]["wall_s"]
        print(json.dumps({
            "witness": name, "point_core_s": round(plan.default_core_hours[0] * 3600, 1),
            "p04_point_core_s": measured[name]["point_core_s"], "cores": cores,
            "wall_bound_s": [round(lower, 1), round(upper, 1)], "wall_s": wall,
            "wall_pass": lower <= wall <= upper,
        }), flush=True)


if __name__ == "__main__":
    main()
