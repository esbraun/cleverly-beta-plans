"""One stage of the X106 part I measurements, in a fresh subprocess.

Fixtures follow probe.py (copied beside this file): the same seed, law, columns and learners,
driven through the public CausalStudy path that the preview and estimate share.

Modes
-----
preview    time ``planned_fits`` from the call to the returned record.
reference  time ``estimate`` from the call to its first learner fit, read when a patched
           ``fit`` (SuperLearner, GLM, sklearn LogisticRegression or LinearRegression) is
           first entered; the process then exits.
estimate   time the whole ``estimate``.

Prints one JSON line.  Incremental RSS is the kernel's peak resident set (VmHWM), reset through
/proc/self/clear_refs just before the timed call, minus the resident set at that reset; the
whole-process peak (ru_maxrss), which the frame build and imports dominate, is reported beside it.
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import subprocess
import sys
import time

SEED = 20261114


def rss_mib() -> float:
    """Whole-process peak resident set since start (ru_maxrss)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def _status(field: str) -> float:
    with open("/proc/self/status") as handle:
        for line in handle:
            if line.startswith(field + ":"):
                return int(line.split()[1]) / 1024
    raise RuntimeError(field)


def reset_peak() -> float:
    """Reset the kernel's peak RSS (VmHWM) to the current RSS and return the current RSS."""
    with open("/proc/self/clear_refs", "w") as handle:
        handle.write("5")
    return _status("VmRSS")


def stage_peak() -> float:
    """Peak RSS since the last reset."""
    return _status("VmHWM")


def point_study(n: int):
    import numpy as np
    import pandas as pd
    from scipy.special import expit

    from cleverly import CausalStudy, PointTreatment

    rng = np.random.default_rng(SEED)
    w = rng.normal(size=(n, 4))
    a = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    y = rng.binomial(1, expit(-0.4 + 0.5 * a + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
    frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"])
    frame["A"] = a
    frame["Y"] = y
    return CausalStudy(
        frame,
        design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2", "W3", "W4"]),
    )


def long_study(n: int):
    from cleverly import CausalStudy, LongitudinalTreatment
    from cleverly.datasets import make_longitudinal

    frame, _ = make_longitudinal(n=n, seed=SEED, censoring=False)
    return CausalStudy(
        frame,
        design=LongitudinalTreatment(
            outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]]
        ),
    )


def cheap() -> dict:
    from sklearn.linear_model import LogisticRegression

    from cleverly.learners import GLM

    return dict(
        outcome_learner=GLM(family="binomial"),
        treatment_learner=LogisticRegression(max_iter=1000),
        n_folds=3,
        random_state=SEED,
    )


def fixture(case: str, n: int):
    from cleverly import ATE, RegimeMean

    if case == "point_default":
        return point_study(n).identify(ATE()), "tmle", dict(random_state=SEED)
    if case == "point_tmle":
        return point_study(n).identify(ATE()), "tmle", cheap()
    if case == "long_tmle":
        settings = dict(cheap(), simultaneous=False)
        effect = long_study(n).identify(RegimeMean({"always": 1, "never": 0}))
        return effect, None, settings
    raise SystemExit(f"unknown case {case}")


def patch_first_fit(record: dict, start_ref: list) -> None:
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly.learners import GLM, SuperLearner

    for cls in (SuperLearner, GLM, LogisticRegression, LinearRegression):
        original = cls.fit

        def fit(self, *args, _original=original, _name=cls.__name__, **kwargs):
            elapsed = time.perf_counter() - start_ref[0]
            record.update(
                wall_s=elapsed,
                rss_inc_mib=stage_peak() - record["rss_before_mib"],
                rss_peak_mib=rss_mib(),
                first_fit=_name,
            )
            print(json.dumps(record), flush=True)
            os._exit(0)

        cls.fit = fit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arm", required=True)
    parser.add_argument("--worktree", required=True)
    parser.add_argument("--case", required=True)
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--mode", choices=("preview", "reference", "estimate"), required=True)
    parser.add_argument("--rep", type=int, default=0)
    args = parser.parse_args()

    import cleverly

    path = os.path.realpath(cleverly.__file__)
    worktree = os.path.realpath(args.worktree)
    if not path.startswith(worktree + os.sep):
        raise SystemExit(f"isolation: cleverly imported from {path}, not under {worktree}")
    head = subprocess.run(
        ["git", "-C", worktree, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    try:
        import cleverly._planned_fits  # noqa: F401

        sentinel = "planned_fits present"
    except ImportError:
        sentinel = "planned_fits absent"

    effect, method, settings = fixture(args.case, args.n)
    record = dict(
        arm=args.arm,
        case=args.case,
        n=args.n,
        mode=args.mode,
        rep=args.rep,
        head=head,
        cleverly_file=path,
        sentinel=sentinel,
        threads={k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")},
    )
    print(json.dumps({"event": "stage_start", **record}), flush=True)
    start_ref = [0.0]
    if args.mode == "reference":
        patch_first_fit(record, start_ref)
    record["rss_before_mib"] = reset_peak()
    start_ref[0] = time.perf_counter()
    if args.mode == "preview":
        plan = effect.planned_fits(method, **settings)
        record["total_fits"] = plan.total_fits
    else:
        effect.estimate(method, **settings)
        if args.mode == "reference":
            record["first_fit"] = None
    elapsed = time.perf_counter() - start_ref[0]
    record.update(
        wall_s=elapsed, rss_inc_mib=stage_peak() - record["rss_before_mib"], rss_peak_mib=rss_mib()
    )
    print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()
