"""X146 C4: the composition fuzzer with other learners in every slot.

The harness fuzzer (X145) fills every role with L0. This probe reruns its grid with one of the
learner variants below in every role, on the option sets that touch this row's surface (folds,
repeats, parallel jobs), so a learner that the library routes differently from L0 shows up as a
crash, a refusal after learner work, or a plan and fit that disagree.

    cd external-review/library-audit-2026-12-06
    $PY ../../rows/X146/probes/fuzz_learners.py --variant sl --out $SCRATCH/fuzz-sl [--only ...]

Variants (each candidate instrumented, so learner work is counted):

- ``l0``: the harness's own L0, the baseline the other variants are read against.
- ``pipe``: ``Pipeline([StandardScaler(), L0])``.
- ``sl``: ``SuperLearner(library=[L0, Pipeline([StandardScaler(), L0])], n_folds=3)``, with no
  ``task``, so the library gives each slot its task.
- ``catboost``: CatBoost with 20 iterations, depth 3, one thread, no family marker.

All cases run in this one process (no per-case isolation); ``done.txt`` resumes a stopped run.
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.getcwd())  # the audit folder, so ``harness`` imports

from harness import fuzzer  # noqa: E402
from harness import learners as L  # noqa: E402

OPTION_SETS = ("default", "in_sample", "repeated_splits", "two_jobs")


def _variant(name: str, task: str):  # noqa: ANN202
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    base = L.l0(task)
    if name == "l0":
        return L.instrument(base)
    if name == "pipe":
        return L.instrument(Pipeline([("scale", StandardScaler()), ("fit", base)]))
    if name == "sl":
        from cleverly.learners import SuperLearner

        library = [("l0", L.instrument(base)),
                   ("pipe", L.instrument(Pipeline([("scale", StandardScaler()), ("fit", L.l0(task))])))]
        return SuperLearner(library=library, n_folds=3)
    if name == "catboost":
        return L.instrument(L.l1(task, thread_count=1, iterations=20, depth=3))
    raise ValueError(name)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", required=True, choices=("l0", "pipe", "sl", "catboost"))
    parser.add_argument("--out", required=True)
    parser.add_argument("--only", default=None)
    parser.add_argument("--n", type=int, default=600)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--memory-gb", type=float, default=10.0)
    args = parser.parse_args()

    def learners(case, frame):  # noqa: ANN001, ANN202, ARG001
        out = {}
        for role in case.roles:
            task = fuzzer.ROLE_TASKS[role]
            if task == "outcome":
                task = "classification" if case.binary_outcome else "regression"
            out[role] = _variant(args.variant, task)
        return out

    fuzzer._learners = learners
    for key in [k for k in fuzzer.OPTIONS if k not in OPTION_SETS]:
        del fuzzer.OPTIONS[key]
    only = args.only.split(",") if args.only else None
    fuzzer._run_cases(args.out, args.n, only, args.timeout, args.memory_gb)
    records = fuzzer._load_lines(os.path.join(args.out, "fuzz.jsonl"))
    with open(os.path.join(args.out, "fuzz.md"), "w", encoding="utf-8") as handle:
        handle.write(fuzzer.render(records))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
