"""X167-F1 job B: turn the calibration cells' readings into the guard's calibration records.

Usage (cleverly-tmle venv active, ``PYTHONPATH`` = that tree's ``src``)::

    python collect.py RESULTS_DIR OUT_JSONL [PREFIX]

For every ``cal-*`` cell (``PREFIX``, default ``cal-``; ``held-`` for the held-out cells) under ``RESULTS_DIR`` it rebuilds the cell's route exactly as the
harness worker does (same data, learners and options, without the sidecar), runs the fit up to
the memory guard, captures the guard's :class:`FitCounts` (with ``joint``) and stops there with
a sentinel, so no learner is fitted.  It writes one JSON line per cell to ``OUT_JSONL``
(cleverly-tmle ``tests/diagnostics/x106_j2d_memory/joint/cells.jsonl``):

- ``cell``, ``kind`` (``rss`` or ``traced``) and ``jobs``;
- ``counts``: the captured ``FitCounts`` as a dict (``joint`` nested; ``horizons`` a list);
- ``joint``: the joint phase's measured peak above the fit's baseline: the traced twin's
  ``traced_joint_peak``; at one job ``hwm_joint - hwm_baseline``; at ``j > 1`` jobs
  ``pss_joint_peak - hwm_baseline`` (the parent and every worker);
- ``whole``: the whole call's measured peak above the baseline: traced
  ``max(traced_joint_peak, traced_after_peak)``; one job ``hwm_end - hwm_baseline``; ``j > 1``
  ``max(pss_joint_peak, pss_after_peak) - hwm_baseline``;
- ``per_worker``: at ``j > 1`` jobs, ``(pss_joint_peak - hwm_joint) / j``, one worker's share of
  the joint phase; ``None`` at one job;
- ``sidecar``: the cell's last sidecar line, as written.

A cell without a sidecar gets ``{"cell", "status"}`` only (the status from its ``record.json``).
"""

from __future__ import annotations

import dataclasses
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "external-review",
                                        "library-audit-2026-12-06"))
ROUTE = os.path.normpath(os.path.join(HERE, "..", "..", "..", "probes", "deep_route.py")) + ":build"


class _Captured(Exception):
    pass


def _counts(spec: dict) -> dict:
    """The guard's counts for one cell, captured before any learner."""
    from harness import data as datamod
    from harness import learners as learnmod
    from harness import routes as routemod

    from cleverly.longitudinal import _memory_guard as guard

    data_spec = dict(spec["data"])
    family = data_spec.pop("family")
    frame, truth = datamod.make(family, **data_spec)
    truth_name = learnmod.register_truth("cell", frame, truth)
    learner = spec.get("learner", "L0")
    learners = learnmod.learner_set(learner, truth=truth_name, seed=spec.get("seed", 0),
                                    catboost_threads=spec.get("catboost_threads", 4),
                                    instrumented=learner != "default",
                                    catboost_iterations=spec.get("catboost_iterations", 500))
    options = {k: v for k, v in spec.get("route_options", {}).items() if k not in ("sidecar", "traced")}
    ctx = routemod.Context(frame=frame, truth=truth, learners=learners, options=options,
                           n_jobs=spec.get("n_jobs", 1), random_state=spec.get("seed", 0),
                           max_memory_bytes=spec.get("max_memory_bytes"))
    workload = routemod.resolve(ROUTE, None)(ctx)
    captured: dict = {}
    original = guard.check_fit

    def capture(estimator, data, **kw):
        captured["counts"] = guard.fit_counts(estimator, data, **kw)
        raise _Captured

    guard.check_fit = capture
    try:
        workload.fit()
    except _Captured:
        pass
    finally:
        guard.check_fit = original
    counts = dataclasses.asdict(captured["counts"])
    counts["horizons"] = list(counts["horizons"])
    return counts


def _readings(side: dict, jobs: int) -> tuple[float, float, float | None]:
    base = side["hwm_baseline"]
    if side["traced"]:
        joint = side["traced_joint_peak"]
        return joint, max(joint, side["traced_after_peak"]), None
    if jobs == 1:
        return side["hwm_joint"] - base, side["hwm_end"] - base, None
    joint = side["pss_joint_peak"] - base
    whole = max(side["pss_joint_peak"], side["pss_after_peak"]) - base
    return joint, whole, (side["pss_joint_peak"] - side["hwm_joint"]) / jobs


def main() -> None:
    root, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    prefix = sys.argv[3] if len(sys.argv) > 3 else "cal-"
    sys.path.insert(0, HARNESS)
    lines = []
    for cid in sorted(d for d in os.listdir(root) if d.startswith(prefix)):
        cell_dir = os.path.join(root, cid)
        spec = json.load(open(os.path.join(cell_dir, "spec.json")))
        if not os.path.exists(os.path.join(cell_dir, "sidecar.jsonl")):
            # A cell that ended before the joint phase (memory_guarded, error, timed_out, ...)
            # has no sidecar: record its status so the line stays, and go on.
            record = os.path.join(cell_dir, "record.json")
            status = json.load(open(record)).get("status") if os.path.exists(record) else None
            lines.append({"cell": cid, "status": status})
            print(cid, status, flush=True)
            continue
        side = json.loads(open(os.path.join(cell_dir, "sidecar.jsonl")).read().strip().splitlines()[-1])
        jobs = int(side["counts"]["effective_jobs"])
        joint, whole, per_worker = _readings(side, jobs)
        counts = _counts(spec)
        lines.append({"cell": cid, "kind": "traced" if side["traced"] else "rss", "jobs": jobs,
                      "counts": counts, "joint": joint, "whole": whole, "per_worker": per_worker,
                      "sidecar": side})
        print(cid, counts["joint"]["params"], flush=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as handle:
        for line in lines:
            handle.write(json.dumps(line, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
