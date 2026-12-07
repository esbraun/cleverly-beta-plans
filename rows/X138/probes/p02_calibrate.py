"""X138 p02: calibration grid for the default library's cost model.

Usage: python p02_calibrate.py --task classification|regression --out FILE.jsonl
Times one fit of each default-library candidate on a grid of rows {5k, 10k, 30k} and widths
{30, 100, 355}, one core (BLAS and OpenMP at one thread), 2 repeats (1 at 30k rows). Appends
one JSON line per fit, so a restart resumes where it stopped.
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(var, "1")

import argparse
import json
import time
from pathlib import Path

import numpy as np
from sklearn.base import clone

from cleverly.learners.library import default_library

ROWS = (5_000, 10_000, 30_000)
WIDTHS = (30, 100, 355)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = Path(args.out)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["member"], r["rows"], r["width"], r["repeat"]))
    library = dict(default_library(args.task, random_state=0))
    for width in WIDTHS:
        for n in ROWS:
            rng = np.random.default_rng(n + width)
            x = rng.normal(size=(n, width))
            eta = x[:, :10] @ np.linspace(0.5, -0.5, 10)
            if args.task == "classification":
                y = (rng.random(n) < 1 / (1 + np.exp(-eta))).astype(float)
            else:
                y = eta + rng.normal(size=n)
            for repeat in range(1 if n >= 30_000 else 2):
                for name, template in library.items():
                    if (name, n, width, repeat) in done:
                        continue
                    learner = clone(template)
                    start = time.perf_counter()
                    learner.fit(x, y)
                    seconds = time.perf_counter() - start
                    record = {"task": args.task, "member": name, "rows": n, "width": width,
                              "repeat": repeat, "seconds": round(seconds, 3)}
                    with out.open("a") as handle:
                        handle.write(json.dumps(record) + "\n")
                    print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()
