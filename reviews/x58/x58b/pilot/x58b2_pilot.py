"""X58b2 pilot, through the study's own measurement code.

Run from the cleverly-tmle worktree on branch x58b2 (venv python), with
``PYTHONPATH=<worktree>/src:<worktree>`` and the BLAS thread variables set to 1:

    python x58b2_pilot.py --seed S --replicates 5000 --out DIR [--jobs 3] [--groups a,b]   # step 2
    python x58b2_pilot.py --seed S --declared --out DIR [--jobs 3]                         # step 4
    python x58b2_pilot.py --seed S --primary --out DIR                                     # primary phase
    python x58b2_pilot.py --time                         # two replicates per group, declared n
    python x58b2_pilot.py --smoke --out DIR              # 4 replicates, n = 300, plumbing only

Each group runs in chunks of ``CHUNK`` replicates.  A chunk writes ``<group>__<start>.csv`` under
``--out`` and is skipped on a rerun, so a killed run resumes.  Samples come from the study's
``property_sample`` stream under a pilot-only resampling seed (``--seed``), so no draw is one the
declared study reads.  ``--replicates N`` replaces every budget with ``N``; ``--declared`` reads
each group at its ``BUDGETS`` value.  A failed replicate is recorded with the fit that raised, never
redrawn.  ``--primary`` reads the primary phase (1,600 per law) with a pilot-only primary seed.
"""

from __future__ import annotations

import argparse
import os
import time
import warnings
from dataclasses import replace
from multiprocessing import Pool
from typing import Any

import pandas as pd

from tests.studies import canonical_ctmle_oat_per_arm_parametric_extensions as runner
from tests.studies import ctmle_oat_per_arm_parametric_extensions_properties as props
from tests.studies.evidence.seeds import stream_seed
from tests.studies.point_study_helpers import primary_rows

CHUNK = 200
SMOKE_N = 300
SMOKE_REPLICATES = 4

#: Set before the pool forks.
_STATE: dict[str, Any] = {"seed": 0, "pilot": runner.STUDY}
_REQUESTED: dict[str, int] = {}


def _seed(group: str, replicate: int) -> int:
    return stream_seed(_STATE["pilot"], "property_sample", group, replicate)


def _one(key: tuple[str, int]) -> list[dict[str, Any]]:
    name, replicate = key
    group = props.GROUPS[name]
    requested = _REQUESTED[name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        frame = props.sample(group.law, group.n, _seed(name, replicate))
        start = time.perf_counter()
        results: dict[str, Any] = {}
        for fit in group.fits:
            try:
                results[fit.name] = props.fit_cleverly(frame, fit)
            except Exception as exc:  # recorded, never dropped
                return [
                    {
                        "group": name,
                        "replicate": replicate,
                        "failure": f"fit={fit.name}: {type(exc).__name__}: {exc}"[:300],
                    }
                ]
        try:
            measured = [
                props._measure_cell(cell, results[cell.fit])
                for cell in runner.cells_of(name)
                if cell.family != props.JOINT
            ]
            rows = props._rows(group, replicate, measured, requested)
            rows += props._joint_rows(group, replicate, results, requested)
        except Exception as exc:
            return [
                {
                    "group": name,
                    "replicate": replicate,
                    "failure": f"cells: {type(exc).__name__}: {exc}"[:300],
                }
            ]
        seconds = time.perf_counter() - start
    for row in rows:
        row["group"] = name
        row["seconds"] = seconds
        row["failure"] = ""
    return rows


def _primary_one(key: tuple[str, int]) -> list[dict[str, Any]]:
    scenario, replicate = key
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        pilot = _STATE["pilot"]
        frame, truths = runner.draw_replicate(
            pilot, runner.draw_from_seed, scenario, runner.PRIMARY_N, replicate
        )
        start = time.perf_counter()
        try:
            result = runner.fit_cleverly(frame, runner.PRIMARY_FITS[scenario])
        except Exception as exc:
            return [
                {
                    "group": f"primary_{scenario}",
                    "replicate": replicate,
                    "failure": f"{type(exc).__name__}: {exc}"[:300],
                }
            ]
        seconds = time.perf_counter() - start
        rows = primary_rows(
            result=result,
            truth=truths,
            implementation=runner.IMPLEMENTATION,
            scenario=scenario,
            replicate=replicate,
            estimands=runner.SCENARIOS[scenario],
            initials=runner.initials(result, runner.SCENARIOS[scenario]),
        )
    for row in rows:
        row["group"] = f"primary_{scenario}"
        row["seconds"] = seconds
        row["failure"] = ""
    return rows


def _warm() -> None:
    """Compute every cached truth before any fit or fork."""
    for cell in runner.CELLS:
        if cell.family != props.JOINT:
            runner.truth(cell.truth, cell.estimand)
    for band in (b for g in runner.GROUPS.values() for b in g.bands):
        for token in band.names:
            runner.truth(runner.GROUPS[band.label].law, token)
    runner.control_bounds()


def time_one() -> None:
    _warm()
    for name, group in props.GROUPS.items():
        _REQUESTED[name] = group.replicates
        seconds = []
        for replicate in (0, 1):
            tick = time.perf_counter()
            rows = _one((name, replicate))
            seconds.append(time.perf_counter() - tick)
            assert rows and not rows[0].get("failure"), rows[:1]
        print(f"{name:<28} n {group.n:>5} first {seconds[0]:.3f}s second {seconds[1]:.3f}s", flush=True)


def _run_chunks(pool: Any, label: str, fn: Any, name: str, budget: int, out: str) -> None:
    for start in range(0, budget, CHUNK):
        path = os.path.join(out, f"{label}__{start:06d}.csv")
        if os.path.exists(path):
            continue
        keys = [(name, r) for r in range(start, min(start + CHUNK, budget))]
        tick = time.perf_counter()
        rows = [row for chunk in pool.map(fn, keys, chunksize=5) for row in chunk]
        pd.DataFrame(rows).to_csv(path + ".tmp", index=False)
        os.replace(path + ".tmp", path)
        print(f"{label} {start} done in {time.perf_counter() - tick:.0f}s", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--groups", default="")
    parser.add_argument("--out", default="")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--replicates", type=int, default=0)
    parser.add_argument("--declared", action="store_true")
    parser.add_argument("--primary", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--time", action="store_true")
    args = parser.parse_args()
    if args.time:
        time_one()
        return
    if args.seed:
        _STATE["seed"] = args.seed
        _STATE["pilot"] = replace(runner.STUDY, resampling_seed=args.seed, seed=args.seed)
    os.makedirs(args.out, exist_ok=True)
    if args.primary:
        _warm()
        with Pool(args.jobs) as pool:
            for scenario in runner.SCENARIOS:
                _run_chunks(
                    pool, f"primary_{scenario}", _primary_one_keyed, scenario,
                    runner.PRIMARY_REPLICATES, args.out,
                )
        return
    names = [g for g in args.groups.split(",") if g] or list(props.GROUPS)
    for name in names:
        group = props.GROUPS[name]
        if args.smoke:
            props.GROUPS[name] = replace(group, n=SMOKE_N)
            _REQUESTED[name] = SMOKE_REPLICATES
        elif args.declared:
            _REQUESTED[name] = group.replicates
        else:
            assert args.replicates, "give --replicates N or --declared"
            _REQUESTED[name] = args.replicates
    _warm()
    with Pool(args.jobs) as pool:
        for name in names:
            _run_chunks(pool, name, _one, name, _REQUESTED[name], args.out)


def _primary_one_keyed(key: tuple[str, int]) -> list[dict[str, Any]]:
    return _primary_one(key)


if __name__ == "__main__":
    main()
