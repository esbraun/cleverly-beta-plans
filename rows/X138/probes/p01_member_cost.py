"""X138 p01: wall time of one fit of each default-library candidate, by rows and width.

Usage: python p01_member_cost.py ROWSxCOLS [...] [--members a,b] [--task classification]
One process per call; BLAS and OpenMP at one thread (set before import). Gaussian design with
a logistic outcome on 10 columns. Prints one line per (size, member): seconds and peak RSS.
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(var, "1")

import argparse
import resource
import time

import numpy as np
from sklearn.base import clone

from cleverly.learners.library import default_library


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("sizes", nargs="+")
    parser.add_argument("--members", default="hist_gradient_boosting,random_forest,lasso")
    parser.add_argument("--task", default="classification")
    args = parser.parse_args()
    wanted = args.members.split(",")
    library = dict(default_library(args.task, random_state=0))
    for size in args.sizes:
        n, p = (int(part) for part in size.lower().split("x"))
        rng = np.random.default_rng(0)
        x = rng.normal(size=(n, p))
        eta = x[:, :10] @ np.linspace(0.5, -0.5, 10)
        if args.task == "classification":
            y = (rng.random(n) < 1 / (1 + np.exp(-eta))).astype(float)
        else:
            y = eta + rng.normal(size=n)
        for name in wanted:
            learner = clone(library[name])
            start = time.perf_counter()
            learner.fit(x, y)
            seconds = time.perf_counter() - start
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
            print(f"{args.task} {n}x{p} {name} {seconds:.1f}s peak_rss_gb={peak:.2f}", flush=True)


if __name__ == "__main__":
    main()
