"""X138 p02: calibration of the default library's cost model (plan.md, "Calibration").

Usage (from the plans repo root, cleverly-tmle's venv):
    python rows/X138/probes/p02_calibrate.py --task classification --out OUT.jsonl
    python rows/X138/probes/p02_calibrate.py --task regression --out OUT.jsonl

Times one fit of each default-library candidate (``cleverly.learners.library.default_library``)
on designs from the audit harness's mixed generator, one-hot encoded with a dropped reference
level, one process, BLAS and OpenMP at one thread. Records wall seconds and CPU seconds (user
plus system, this process and its children). Cells, in order:

- grid: rows {5k, 10k, 30k} x p {8, 30, 100} (encoded widths 12, 106, 355); 2 repeats, 1 at 30k;
- holdout: 90k rows at p 30 and 100, 1 repeat;
- reserve: 60k rows at p 60 (width 213), 1 repeat.

Appends one JSON line per fit; a rerun skips every fit already in OUT, so it resumes.
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone

HARNESS = Path(__file__).resolve().parents[3] / "external-review" / "library-audit-2026-12-06"
sys.path.insert(0, str(HARNESS))

from harness.data import CovariateLayout, covariates, signal  # noqa: E402

from cleverly.learners.library import default_library  # noqa: E402

CELLS = (
    [("grid", n, p, 1 if n >= 30_000 else 2) for p in (8, 30, 100) for n in (5_000, 10_000, 30_000)]
    + [("holdout", 90_000, p, 1) for p in (30, 100)]
    + [("reserve", 60_000, 60, 1)]
)


def design(n: int, p: int, task: str, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    frame = covariates(n, CovariateLayout(p), rng)
    s = signal(frame)
    if task == "classification":
        y = (rng.random(n) < 1.0 / (1.0 + np.exp(-(s - 0.2)))).astype(float)
    else:
        y = s + rng.standard_normal(n)
    x = pd.get_dummies(frame, drop_first=True, dtype=float).to_numpy(dtype=float)
    return x, y


def cpu_seconds() -> float:
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True, choices=("classification", "regression"))
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = Path(args.out)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["set"], r["member"], r["rows"], r["p"], r["repeat"]))
    library = dict(default_library(args.task, random_state=0))
    for kind, n, p, repeats in CELLS:
        if all((kind, m, n, p, r) in done for m in library for r in range(repeats)):
            continue
        x, y = design(n, p, args.task, seed=n + 1000 * p)
        for repeat in range(repeats):
            for name, template in library.items():
                if (kind, name, n, p, repeat) in done:
                    continue
                learner = clone(template)
                cpu0, wall0 = cpu_seconds(), time.perf_counter()
                learner.fit(x, y)
                wall, cpu = time.perf_counter() - wall0, cpu_seconds() - cpu0
                record = {
                    "set": kind, "task": args.task, "member": name, "rows": n, "p": p,
                    "width": int(x.shape[1]), "repeat": repeat,
                    "wall_s": round(wall, 3), "cpu_s": round(cpu, 3),
                }
                with out.open("a") as handle:
                    handle.write(json.dumps(record) + "\n")
                print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()
