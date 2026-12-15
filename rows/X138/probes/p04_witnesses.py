"""X138 p04: whole-fit witnesses of the stated cost (plan.md, "Checks").

Usage (from the plans repo root, cleverly-tmle's venv, BLAS at one thread):
    python rows/X138/probes/p04_witnesses.py [--plan-only] [--only NAME]

Three fits with the default library, each measured once:
- point: ATE at 20k x 30 (harness point family, binary outcome), default settings;
- ltmle: LTMLE always vs never at 10k x 20, 3 nodes, threads_per_fit=4;
- survival: discrete-time survival at 10k x 20, 5 intervals, n_jobs=4.

For each it records the priced point core-seconds and the stated wall bound (point / cores to
point) from ``planned_fits`` on the same call, then the fit's measured CPU seconds (this process
and every worker process, read with psutil before the workers exit) and wall seconds. Pass:
CPU within a factor of 1.5 of the point, and wall inside the bound.
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import argparse
import json
import sys
import time
import warnings
from pathlib import Path
from typing import Any

import psutil

ROOT = Path(__file__).resolve().parents[3]
HARNESS = ROOT / "external-review" / "library-audit-2026-12-06"
sys.path.insert(0, str(HARNESS))

from harness import data as datamod  # noqa: E402
from harness import learners as learnmod  # noqa: E402
from harness import routes as routemod  # noqa: E402

FACTOR = 1.5

WITNESSES = {
    "point": ("point_tmle", {"family": "point", "n": 20_000, "p": 30, "outcome": "binary"},
              {"estimand": "ate"}, {}),
    "ltmle": ("rows/X163/probes/ltmle_route.py:build",
              {"family": "longitudinal", "categorical": "codes", "n": 10_000, "p": 20, "nodes": 3},
              {}, {"threads_per_fit": 4}),
    "survival": ("external-review/library-audit-2026-12-06/evidence/X168/probes/survival_route.py:build",
                 {"family": "discrete_survival", "categorical": "codes", "n": 10_000, "p": 20,
                  "intervals": 5, "n_truth": 20_000},
                 {"model": "iterated_mean"}, {"n_jobs": 4}),
}

_seen: dict[int, float] = {}


def _track() -> None:
    """Record the CPU seconds of every live descendant, so a worker that exits is counted."""
    for child in psutil.Process().children(recursive=True):
        try:
            t = child.cpu_times()
            _seen[child.pid] = t.user + t.system
        except psutil.Error:
            pass


def cpu_total() -> float:
    _track()
    t = psutil.Process().cpu_times()
    return t.user + t.system + sum(_seen.values())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--only")
    args = parser.parse_args()
    import threading

    stop = threading.Event()

    def poll() -> None:
        while not stop.wait(2.0):
            _track()

    threading.Thread(target=poll, daemon=True).start()
    from cleverly._cost_check import fit_cores

    for name, (route, data_spec, options, runtime) in WITNESSES.items():
        if args.only and name != args.only:
            continue
        spec = dict(data_spec)
        family = spec.pop("family")
        frame, truth = datamod.make(family, **spec)
        truth_name = learnmod.register_truth(name, frame, truth)
        learners = learnmod.learner_set("default", truth=truth_name, seed=0, instrumented=False)
        ctx = routemod.Context(frame=frame, truth=truth, learners=learners, options=options,
                               n_jobs=runtime.get("n_jobs", 1))
        workload = routemod.resolve(route, str(ROOT))(ctx)
        threads = runtime.get("threads_per_fit")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            plan = workload.plan() if threads is None else _with_threads(workload.plan, threads)
        point, low, high = plan.default_core_hours
        class _Engine:  # the cores the fit may use, as the check reads them
            threads_per_fit = threads
            n_jobs = runtime.get("n_jobs", 1)
        cores = fit_cores(_Engine())
        row: dict[str, Any] = {
            "witness": name, "priced_fits": plan.priced_fits, "unpriced_fits": plan.unpriced_fits,
            "point_core_s": round(point * 3600, 1), "range_core_s": [round(low * 3600, 1), round(high * 3600, 1)],
            "cores": cores, "wall_bound_s": [round(point * 3600 / cores, 1), round(point * 3600, 1)],
        }
        if not args.plan_only:
            cpu0, wall0 = cpu_total(), time.perf_counter()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                if threads is None:
                    workload.fit()
                else:
                    _with_threads(workload.fit, threads)
            wall, cpu = time.perf_counter() - wall0, cpu_total() - cpu0
            ratio = point * 3600 / cpu
            row.update({
                "cpu_s": round(cpu, 1), "wall_s": round(wall, 1), "point_over_cpu": round(ratio, 3),
                "cpu_pass": 1 / FACTOR <= ratio <= FACTOR,
                "wall_pass": point * 3600 / cores <= wall <= point * 3600,
            })
        print(json.dumps(row), flush=True)
    stop.set()


def _with_threads(call: Any, threads: int) -> Any:
    """Run a harness workload call with ``threads_per_fit`` on every fit it makes."""
    from cleverly.learners._threads import thread_limit

    with thread_limit(threads):
        return call()


if __name__ == "__main__":
    main()
