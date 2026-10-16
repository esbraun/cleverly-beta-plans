"""X58b1 pilot at the declared budgets, through the study's own measurement code.

Run from the cleverly-tmle worktree on branch x58b1:

    PYTHONPATH=<worktree>/src:<worktree> python x58b1_declared.py --jobs 3 [--groups a,b] [--out DIR]
    PYTHONPATH=<worktree>/src:<worktree> python x58b1_declared.py --time          # one replicate per group
    PYTHONPATH=<worktree>/src:<worktree> python x58b1_declared.py --smoke --out DIR   # 4 replicates, n = 300

Each group runs in chunks of 400 replicates; a chunk writes ``<group>__<start>.csv`` under
``--out`` and is skipped on a rerun, so the run resumes after a kill. Samples come from the
study's ``property_sample`` stream under a pilot-only resampling seed (``PILOT_SEED``), so no
draw is one the declared study reads. Budgets are ``BUDGETS`` of the study module. ``--replicates N``
replaces every budget with ``N`` (pilot step 2 uses 5,200 on a separate ``--out``), and
``--smoke`` runs 4 replicates per group at ``n = 300`` to check the plumbing only.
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

from tests.studies import canonical_ctmle_oat_per_arm_parametric_crossfit as runner
from tests.studies import ctmle_oat_per_arm_parametric_crossfit_properties as props
from tests.studies.evidence.seeds import stream_seed

PILOT_SEED = 9_158_000_058
PILOT = replace(runner.STUDY, resampling_seed=PILOT_SEED)
CHUNK = 400
SMOKE_N = 300
SMOKE_REPLICATES = 4

#: Per-run overrides, set before the pool forks.
_REQUESTED: dict[str, int] = {}


def _seed(group: str, replicate: int) -> int:
    return stream_seed(PILOT, "property_sample", group, replicate)


def _one(key: tuple[str, int]) -> list[dict[str, Any]]:
    group = props.GROUPS[key[0]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        frame = props.sample(group.law, group.n, _seed(*key))
        start = time.perf_counter()
        try:
            measured = props._measure(key, frame)
        except Exception as exc:  # recorded, never dropped
            return [{"group": key[0], "replicate": key[1], "failure": repr(exc)}]
        seconds = time.perf_counter() - start
    rows = props._rows(group, key[1], measured, _REQUESTED[key[0]])
    for row in rows:
        row["group"] = key[0]
        row["seconds"] = seconds
        row["failure"] = ""
    return rows


def _warm() -> None:
    """Compute every cached truth before any fit or fork."""
    for cell in runner.CELLS:
        runner.truth(cell.truth, cell.estimand)
        if cell.report == "psi0":
            runner.truth("binary_active", cell.estimand)
    runner.control_bounds()


def time_one() -> None:
    """Seconds of one replicate per group at the declared n (replicates 0 and 1)."""
    _warm()
    for name, group in props.GROUPS.items():
        _REQUESTED[name] = group.replicates
        seconds = []
        for replicate in (0, 1):
            tick = time.perf_counter()
            rows = _one((name, replicate))
            seconds.append(time.perf_counter() - tick)
            assert rows and not rows[0].get("failure"), rows[:1]
        print(
            f"{name:<28} n {group.n:>5} first {seconds[0]:.3f}s second {seconds[1]:.3f}s",
            flush=True,
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--groups", default="")
    parser.add_argument("--out", default="/home/claude/x58b1_declared_parts")
    parser.add_argument("--replicates", type=int, default=0)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--time", action="store_true")
    args = parser.parse_args()
    if args.time:
        time_one()
        return
    names = [g for g in args.groups.split(",") if g] or list(props.GROUPS)
    for name in names:
        group = props.GROUPS[name]
        if args.smoke:
            props.GROUPS[name] = group = replace(group, n=SMOKE_N)
            _REQUESTED[name] = SMOKE_REPLICATES
        else:
            _REQUESTED[name] = args.replicates or group.replicates
    os.makedirs(args.out, exist_ok=True)
    _warm()
    with Pool(args.jobs) as pool:
        for name in names:
            budget = _REQUESTED[name]
            for start in range(0, budget, CHUNK):
                path = os.path.join(args.out, f"{name}__{start:06d}.csv")
                if os.path.exists(path):
                    continue
                keys = [(name, r) for r in range(start, min(start + CHUNK, budget))]
                tick = time.perf_counter()
                rows = [row for chunk in pool.map(_one, keys, chunksize=10) for row in chunk]
                pd.DataFrame(rows).to_csv(path + ".tmp", index=False)
                os.replace(path + ".tmp", path)
                print(f"{name} {start} done in {time.perf_counter() - tick:.0f}s", flush=True)


if __name__ == "__main__":
    main()
