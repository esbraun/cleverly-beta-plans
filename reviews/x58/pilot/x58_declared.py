"""X58 pilot at the declared budgets, through the study's own measurement code.

Run from the cleverly-tmle checkout on branch claude/project-thread-qm2csl:

    PYTHONPATH=<cleverly-tmle> python x58_declared.py --jobs 4 [--groups a,b] [--out DIR]

Each group runs in chunks of 400 replicates; a chunk writes ``<group>__<start>.csv`` under
``--out`` and is skipped on a rerun, so the run resumes after a kill. Samples come from the
study's ``property_sample`` stream under a pilot-only resampling seed (``PILOT_SEED``), so no
draw is one the declared study reads. Budgets are ``BUDGETS`` of the study module, which
the design review's study-wise rule sets.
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

from tests.studies import canonical_ctmle_oat_per_arm_parametric as runner
from tests.studies import ctmle_oat_per_arm_parametric_properties as props
from tests.studies.evidence.seeds import stream_seed

PILOT_SEED = 9_158_000_001
PILOT = replace(runner.STUDY, resampling_seed=PILOT_SEED)
CHUNK = 400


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
    rows = props._rows(group, key[1], measured, group.replicates)
    for row in rows:
        row["group"] = key[0]
        row["seconds"] = seconds
        row["failure"] = ""
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--groups", default="")
    parser.add_argument("--out", default="/home/claude/x58_declared_parts")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)
    names = [g for g in args.groups.split(",") if g] or list(props.GROUPS)
    with Pool(args.jobs) as pool:
        for name in names:
            budget = props.GROUPS[name].replicates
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
