"""One X106 part D acceptance cell in one arm, in a fresh process (plan rev 3 section 6).

Usage: python cell.py <arm worktree> <cell> [--force-dense] [--mem-cap-gib G] [--max-memory-gib G]

The arm's ``src`` and root go first on ``sys.path``; the run refuses if ``cleverly`` is not
imported from that worktree.  Prints one JSON record: arm HEAD, ``cleverly.__file__``, the
sentinel (``DoseResponseTMLE`` takes ``max_memory_bytes`` only on the candidate), wall time,
peak RSS, the cell's traced section peak where it has one, and a digest of every estimate's
psi, SE and influence curve (and of the density on density cells).
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import resource
import subprocess
import sys
import time
import tracemalloc
import warnings

parser = argparse.ArgumentParser()
parser.add_argument("arm")
parser.add_argument("cell")
parser.add_argument("--force-dense", action="store_true")
parser.add_argument("--mem-cap-gib", type=float, default=None)
parser.add_argument("--max-memory-gib", type=float, default=None)
args = parser.parse_args()
arm = os.path.realpath(args.arm)
sys.path[:0] = [os.path.join(arm, "src"), arm]
if args.mem_cap_gib:
    cap = int(args.mem_cap_gib * 2**30)
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.special import expit  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import cleverly  # noqa: E402
from cleverly.dose_response import DoseResponse  # noqa: E402
from cleverly.estimators import DoseResponseTMLE  # noqa: E402
from cleverly.estimators import dose_response as dr  # noqa: E402
from cleverly.learners import GLM  # noqa: E402
from cleverly.learners import density as dens  # noqa: E402
from cleverly.learners.crossfit import Folds  # noqa: E402

if not os.path.realpath(cleverly.__file__).startswith(arm + os.sep):
    raise SystemExit(f"cleverly imported from {cleverly.__file__}, not {arm}")
warnings.simplefilter("ignore")
record = {
    "cell": args.cell,
    "arm": arm,
    "head": subprocess.run(["git", "-C", arm, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
    "cleverly_file": cleverly.__file__,
    "sentinel_max_memory_bytes": "max_memory_bytes" in inspect.signature(DoseResponseTMLE).parameters,
    "threads": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")},
}

CELLS = {
    # name: (kind, n, bins, learner, jobs, traced section)
    "M1": ("fit", 100_000, 10, "lbfgs", 1, "post_nuisance"),
    "M2T2": ("fit", 100_000, 10, "lbfgs", 1, None),
    "J1": ("fit", 100_000, 10, "lbfgs", 3, None),
    "S1": ("fit", 10_000, None, "hazard_design", 1, None),
    "C1": ("fit", 100_000, None, "lbfgs", 1, None),
    "C1s": ("fit", 100_000, None, "liblinear", 1, None),
    "C2": ("fit", 1_000_000, 10, "lbfgs", 1, None),
    "C3": ("fit", 300_000, 10, "lbfgs", 1, None),
    "M3": ("density", 30_000, None, "lbfgs", 1, "density"),
    "M4": ("density", 30_000, None, "liblinear", 1, None),
    "M5": ("density", 30_000, None, "pipeline", 1, "density"),
}
kind, n, bins, learner_name, jobs, section = CELLS[args.cell]
record.update(n=n, bins=bins, learner=learner_name, jobs=jobs)


def frame_of(n: int) -> pd.DataFrame:
    # The assessment's dose law (external-review/scaling-assessment-2026-11-14, probe.py).
    rng = np.random.default_rng(20261114)
    w = rng.normal(size=(n, 4))
    _ = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    _ = rng.binomial(1, expit(-0.4 + 0.5 * _ + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
    frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"])
    dose = rng.normal(2.5 + 0.6 * w[:, 0], 1.2)
    frame["A"] = dose
    frame["Y"] = rng.binomial(1, expit(-1 + 0.5 * dose - 0.08 * dose * dose + 0.4 * w[:, 0]))
    return frame


def learner_of(name: str):
    if name == "lbfgs":
        return LogisticRegression(max_iter=1000)
    if name == "liblinear":
        return LogisticRegression(solver="liblinear", random_state=0)
    if name == "pipeline":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    if name == "hazard_design":
        from tests.studies.dose_response import hazard_learner

        return hazard_learner(4)
    raise ValueError(name)


if args.force_dense:
    if not hasattr(dens, "_sparse_route"):
        raise SystemExit("--force-dense needs the candidate")
    dens._sparse_route = lambda *a: False
    record["force_dense"] = True

digest = hashlib.sha256()
frame = frame_of(n)
traced: dict[str, int] = {}
if section == "post_nuisance":
    target, band = DoseResponseTMLE._target, dr.simultaneous_bands

    def wrapped_target(self, *a, **k):
        if "base" not in traced:
            traced["base"] = tracemalloc.get_traced_memory()[0]
            tracemalloc.reset_peak()
        return target(self, *a, **k)

    def wrapped_band(*a, **k):
        out = band(*a, **k)
        traced["peak"] = tracemalloc.get_traced_memory()[1] - traced["base"]
        return out

    DoseResponseTMLE._target = wrapped_target
    dr.simultaneous_bands = wrapped_band

record["start_rss_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
start = time.perf_counter()
try:
    if kind == "fit":
        engine = DoseResponseTMLE(
            DoseResponse.spanning((1.0, 4.0), 3, fractions=(0.25,)),
            outcome_learner=GLM(family="binomial"),
            treatment_learner=learner_of(learner_name),
            n_folds=3,
            random_state=20261114,
            density_bins=bins,
            n_jobs=jobs,
            **({"max_memory_bytes": int(args.max_memory_gib * 2**30)} if args.max_memory_gib else {}),
        )
        if section:
            tracemalloc.start()
        result = engine.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"])
        for name, est in result.estimates.items():
            digest.update(name.encode())
            digest.update(np.float64(est.psi).tobytes() + np.float64(est.std_error).tobytes())
            digest.update(np.asarray(est.influence_curve, dtype=float).tobytes())
        digest.update(np.float64(result.quadrature_shift).tobytes())
        record["estimates"] = {k: [v.psi, v.std_error] for k, v in result.estimates.items()}
    else:
        w = frame[["W1", "W2", "W3", "W4"]].to_numpy()
        a = frame["A"].to_numpy()
        folds = Folds(np.arange(n) % 3, 3)
        if section:
            tracemalloc.start()
            base = tracemalloc.get_traced_memory()[0]
        fitted, _ = dens.fit_conditional_density(
            learner_of(learner_name), w, a, np.ones(n), folds, n_bins=dens.default_density_bins(n)
        )
        if section:
            traced["peak"] = tracemalloc.get_traced_memory()[1] - base
        digest.update(np.asarray(fitted.density_at(a), dtype=float).tobytes())
        record["n_bins"] = int(fitted.n_bins)
    record["status"] = "ok"
except BaseException as error:  # noqa: BLE001
    record["status"] = f"{type(error).__name__}: {error}"[:500]
record["wall_s"] = time.perf_counter() - start
if tracemalloc.is_tracing():
    tracemalloc.stop()
record["section_peak_bytes"] = traced.get("peak")
record["peak_rss_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
record["children_peak_rss_mib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
record["digest"] = digest.hexdigest()
print(json.dumps(record), flush=True)
