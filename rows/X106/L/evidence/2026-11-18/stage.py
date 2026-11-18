"""One X106 part L measurement in a fresh process; prints one JSON record on its last line.

Usage: python stage.py --arm A --worktree W --n N --budget {none,64MiB,1GiB} --mode M --rep R
Modes: timed (wall time and RSS of each workload phase, report digests), trace (tracemalloc
bytes the cache retains), evict (tracemalloc bytes before and after ``evict()``).
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import marshal
import os
import pickle
import subprocess
import threading
import time
import tracemalloc
import warnings

import numpy as np
import pandas as pd
import psutil

warnings.simplefilter("ignore")

parser = argparse.ArgumentParser()
parser.add_argument("--arm")
parser.add_argument("--worktree")
parser.add_argument("--n", type=int)
parser.add_argument("--budget", default="none")
parser.add_argument("--mode", default="timed")
parser.add_argument("--rep", type=int, default=0)
args = parser.parse_args()

import cleverly  # noqa: E402
from cleverly import _assessment_cache  # noqa: E402
from cleverly import ATE, CausalStudy, PointTreatment  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

BUDGETS = {"none": None, "64MiB": 64 * 2**20, "1GiB": 2**30}
PROCESS = psutil.Process()
record: dict = dict(vars(args))
record["cleverly_file"] = cleverly.__file__
record["head"] = subprocess.run(
    ["git", "-C", args.worktree, "rev-parse", "HEAD"], capture_output=True, text=True
).stdout.strip()
record["sentinel"] = hashlib.sha256(marshal.dumps(_assessment_cache._cached.__code__)).hexdigest()


def marker(name: str) -> None:
    print(json.dumps({"stage": name, "t": time.time()}), flush=True)


class Peak:
    """Poll this process's RSS every 20 ms."""

    def __init__(self) -> None:
        self.peak = PROCESS.memory_info().rss
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def run(self) -> None:
        while not self.stop.wait(0.02):
            self.peak = max(self.peak, PROCESS.memory_info().rss)

    def __enter__(self) -> "Peak":
        self.thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.stop.set()
        self.thread.join()
        self.peak = max(self.peak, PROCESS.memory_info().rss)


def fixture(n: int):
    rng = np.random.default_rng(20261115)
    w = rng.standard_normal((n, 4))
    logits = np.column_stack(
        [np.zeros(n), 0.4 * w[:, 0] - 0.2 * w[:, 1], -0.3 * w[:, 2] + 0.2 * w[:, 3]]
    )
    p = np.exp(logits)
    p /= p.sum(1, keepdims=True)
    a = (rng.random(n)[:, None] > p.cumsum(1)).sum(1)
    y = w @ np.array([1.0, 0.5, -0.5, 0.25]) + 0.7 * (a == 1) - 0.4 * (a == 2)
    y = y + rng.standard_normal(n)
    frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"])
    frame["A"] = a
    frame["Y"] = y
    study = CausalStudy(
        frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))
    )
    return study.identify(ATE(reference=0)).estimate(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        cross_fit=False,
        random_state=1,
    )


def digest(value: object) -> str:
    return hashlib.sha256(pickle.dumps(value)).hexdigest()


marker("fit")
result = fixture(args.n)
estimands = list(result.estimates)
budget = BUDGETS[args.budget]
if budget is not None:
    result.assessment_cache.max_bytes = budget
cache = result.assessment_cache
calls = [(e, v) for e in estimands for v in ("auto", "doubly_robust", "plugin")]
sizing = [0.0]
if hasattr(_assessment_cache, "_payload_nbytes"):
    original = _assessment_cache._payload_nbytes

    def timed_size(value: object) -> int:
        start = time.perf_counter()
        try:
            return original(value)
        finally:
            sizing[0] += time.perf_counter() - start

    _assessment_cache._payload_nbytes = timed_size


def elements_pass(keep: list | None) -> None:
    for e, v in calls:
        report = result.sensitivity.elements(estimand=e, nu2_estimator=v)
        if keep is not None:
            keep.append(digest(report))
        del report


gc.collect()
if args.mode == "timed":
    digests: list[str] = []
    phases = {}
    rss0 = PROCESS.memory_info().rss
    with Peak() as peak:
        marker("workload")
        start = time.perf_counter()
        elements_pass(None)
        phases["first"] = time.perf_counter() - start
        mid = time.perf_counter()
        report = result.assess()
        phases["assess"] = time.perf_counter() - mid
        del report
        mid = time.perf_counter()
        elements_pass(None)
        phases["second"] = time.perf_counter() - mid
        record["wall_s"] = time.perf_counter() - start
    gc.collect()
    record["phases"] = phases
    record["sizing_s"] = sizing[0]
    record["rss_before_mib"] = rss0 / 2**20
    record["rss_after_mib"] = PROCESS.memory_info().rss / 2**20
    record["rss_inc_mib"] = (peak.peak - rss0) / 2**20
    # Outputs (M7), after the timing: every report the workload returns, recomputed or served.
    marker("digests")
    elements_pass(digests)
    record["report_digests"] = digests
    record["assess_digest"] = digest(result.assess())
    record["keys"] = list(cache)
elif args.mode in ("trace", "evict"):
    tracemalloc.start()
    marker("workload")
    elements_pass(None)
    report = result.assess()
    del report
    elements_pass(None)
    gc.collect()
    held = tracemalloc.get_traced_memory()[0]
    if args.mode == "evict":
        record["evicted_bytes_reported"] = cache.evict()
        gc.collect()
        record["after_evict"] = held - tracemalloc.get_traced_memory()[0]
    record["entries"] = len(cache)
    record["nbytes"] = getattr(cache, "nbytes", None)
    record["pinned_nbytes"] = getattr(cache, "pinned_nbytes", None)
    cache.clear()
    gc.collect()
    record["retained_bytes"] = held - tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    record["rss_after_mib"] = PROCESS.memory_info().rss / 2**20
record["pid"] = os.getpid()
print(json.dumps(record), flush=True)
