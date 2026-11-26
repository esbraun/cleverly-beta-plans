"""Stage profile of DoseResponseTMLE for X106 part D (prep, before any change).

Runs the assessment's ``dose`` / ``dose_fixed`` requests (same law, seed, learners and
curve as external-review/scaling-assessment-2026-11-14/longitudinal/probe.py) and records,
per stage, wall time and (with --trace) the tracemalloc peak above the stage's start:

- the dose-response preflight's predicted bytes (and, with --skip-preflight, the fit goes on);
- the binned density fit (``fit_conditional_density``), and the largest long design a fold
  built (``_long_expansion``);
- the outcome regression at every node (``cross_fit_companion``);
- each ``_target`` call (coarse, refined), and inside it each ``target_pair``;
- the simultaneous band.

Usage: PYTHONPATH=<worktree>/src python profile_dose.py --n 100000 [--bins 10] [--trace]
       [--skip-preflight] [--jobs 1]
"""

from __future__ import annotations

import argparse
import json
import sys
import resource
import time
import tracemalloc
from typing import Any

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
from cleverly.estimators import _nuisance
from cleverly.estimators import dose_response as dr
from cleverly.learners import GLM
from cleverly.learners import density as dens

parser = argparse.ArgumentParser()
parser.add_argument("--n", type=int, required=True)
parser.add_argument("--bins", type=int, default=None)
parser.add_argument("--trace", action="store_true")
parser.add_argument("--skip-preflight", action="store_true")
parser.add_argument("--jobs", type=int, default=1)
args = parser.parse_args()

n = args.n
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4))
_ = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
_ = rng.binomial(1, expit(-0.4 + 0.5 * _ + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"])
dose = rng.normal(2.5 + 0.6 * w[:, 0], 1.2)
frame["A"] = dose
frame["Y"] = rng.binomial(1, expit(-1 + 0.5 * dose - 0.08 * dose * dose + 0.4 * w[:, 0]))

stages: list[dict[str, Any]] = []
record: dict[str, Any] = {"n": n, "bins": args.bins, "jobs": args.jobs, "trace": args.trace}
record["cleverly_file"] = cleverly.__file__


def _hwm() -> float:
    """Process peak RSS so far (VmHWM), MiB."""
    with open("/proc/self/status") as handle:
        for line in handle:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024
    return float("nan")


active: list[dict[str, float]] = []


def staged(owner: Any, name: str, label: str, extra=None):
    """Wrap ``owner.name``; nested stages keep their own peaks (a reset updates outer frames)."""
    original = getattr(owner, name)

    def wrapper(*a: Any, **k: Any) -> Any:
        frame: dict[str, float] = {}
        if args.trace:
            now, peak = tracemalloc.get_traced_memory()
            for outer in active:
                outer["max"] = max(outer["max"], peak)
            tracemalloc.reset_peak()
            frame = {"base": now, "max": now}
            active.append(frame)
        start = time.perf_counter()
        try:
            out = original(*a, **k)
        finally:
            if args.trace:
                active.pop()
        entry = {"stage": label, "s": time.perf_counter() - start}
        if args.trace:
            now, peak = tracemalloc.get_traced_memory()
            top = max(frame["max"], peak)
            for outer in active:
                outer["max"] = max(outer["max"], top)
            entry.update(
                peak_above_start_mib=(top - frame["base"]) / 2**20,
                retained_mib=(now - frame["base"]) / 2**20,
            )
        if extra is not None:
            entry.update(extra(a, k, out))
        entry["hwm_mib"] = _hwm()
        stages.append(entry)
        print(json.dumps(entry), file=sys.stderr, flush=True)
        return out

    setattr(owner, name, wrapper)


long_designs: list[int] = []
_orig_long = dens._long_expansion


def long_expansion(*a: Any, **k: Any):
    out = _orig_long(*a, **k)
    long_designs.append(int(out[0].nbytes))
    return out


dens._long_expansion = long_expansion

_orig_pre = DoseResponseTMLE._preflight_memory


def preflight(self, data, n_nodes):
    columns = data.covariates.shape[1] + 1
    copies = 1 if self.n_jobs == 1 else 1 + max(int(self.n_jobs), 1)
    record["preflight"] = {
        "n_nodes": int(n_nodes),
        "needed_gib": int(n_nodes) * data.n * 8 * (columns + 2) * copies / 2**30,
    }
    print(json.dumps(record["preflight"]), file=sys.stderr, flush=True)
    if not args.skip_preflight:
        _orig_pre(self, data, n_nodes)


DoseResponseTMLE._preflight_memory = preflight
staged(_nuisance, "fit_conditional_density", "density_fit")
staged(_nuisance, "cross_fit_companion", "outcome_fit_all_nodes")
staged(
    DoseResponseTMLE,
    "_target",
    "target",
    lambda a, k, out: {"rule_nodes": int(a[3].n_nodes)},
)
staged(dr, "target_pair", "target_pair")
staged(dr, "simultaneous_bands", "band")

engine = DoseResponseTMLE(
    DoseResponse.spanning((1.0, 4.0), 3, fractions=(0.25,)),
    outcome_learner=GLM(family="binomial"),
    treatment_learner=LogisticRegression(max_iter=1000),
    n_folds=3,
    random_state=20261114,
    density_bins=args.bins,
    n_jobs=args.jobs,
)
if args.trace:
    tracemalloc.start()
fit_frame = {"base": 0, "max": 0}
if args.trace:
    active.append(fit_frame)
start = time.perf_counter()
try:
    result = engine.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"])
    record["status"] = "ok"
    record["estimates"] = {k: [v.psi, v.std_error] for k, v in result.estimates.items()}
    record["n_nodes_rule"] = int(result.n_nodes)
except Exception as error:  # noqa: BLE001
    record["status"] = f"{type(error).__name__}: {error}"
record["fit_s"] = time.perf_counter() - start
if args.trace:
    record["fit_traced_peak_mib"] = max(fit_frame["max"], tracemalloc.get_traced_memory()[1]) / 2**20
record["peak_rss_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
record["largest_long_design_mib"] = max(long_designs, default=0) / 2**20
record["long_designs"] = len(long_designs)
record["stages"] = stages
print(json.dumps(record), flush=True)
