"""The child process of one cell: ``python -m harness.worker <spec.json> <out_dir>``.

Run by :mod:`harness.cell`, never by hand. It sets the thread variables before NumPy loads,
then runs the stages in order, flushing a start and an end marker for each to
``<out_dir>/markers.jsonl``: ``import``, ``data``, ``build``, ``plan``, ``fit0`` (cold),
``fit1`` .. ``fitK`` (warm), ``report``, ``plot``. It writes ``<out_dir>/worker.json`` last.
A stage that raises ends the cell with a status:

- ``refused``: a ``cleverly.CapabilityError`` (or another ``CleverlyError`` carrying a refusal);
- ``memory_guarded``: a library memory guard (``LongitudinalMemoryError``,
  ``ContinuousSurvivalMemoryError``, or any ``CleverlyError`` naming ``max_memory_bytes``);
- ``error``: anything else (a raw exception on a likely input is itself an audit observation).
"""

from __future__ import annotations

import json
import os
import sys
import time
import traceback
from typing import Any

THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")


def _rss() -> int:
    try:
        with open("/proc/self/statm") as handle:
            return int(handle.read().split()[1]) * os.sysconf("SC_PAGE_SIZE")
    except OSError:  # pragma: no cover - non-Linux
        return 0


class Markers:
    def __init__(self, path: str) -> None:
        self.handle = open(path, "a", buffering=1, encoding="utf-8")

    def mark(self, stage: str, event: str, **extra: Any) -> float:
        now = time.time()
        self.handle.write(json.dumps({"stage": stage, "event": event, "t": now, "rss": _rss(), **extra}) + "\n")
        self.handle.flush()
        os.fsync(self.handle.fileno())
        return now


def classify(exc: BaseException) -> str:
    """The cell status an exception gives.

    ``refused``: a ``CapabilityError`` (the library declines a well-posed request and names
    what is missing). ``rejected``: any other ``CleverlyError`` (``DataError``,
    ``MethodConfigurationError``, ``LongitudinalError``): the library calls the input or the
    configuration wrong, which on generated data is itself worth reading. ``memory_guarded``:
    the two memory-guard classes only. ``killed``: a worker process of a parallel fit died
    (joblib's ``TerminatedWorkerError``, ``BrokenProcessPool``), as under the OOM killer.
    ``memory_error``: Python's ``MemoryError``. ``error``: anything else.
    """
    name = type(exc).__name__
    if name in ("LongitudinalMemoryError", "ContinuousSurvivalMemoryError"):
        return "memory_guarded"
    if name in ("TerminatedWorkerError", "BrokenProcessPool"):
        return "killed"
    try:
        from cleverly.exceptions import CapabilityError, CleverlyError
    except ImportError:
        return "error"
    if isinstance(exc, CapabilityError):
        return "refused"
    if isinstance(exc, CleverlyError):
        return "rejected"
    if isinstance(exc, MemoryError):
        return "memory_error"
    return "error"


def _refusal_fields(exc: BaseException) -> dict[str, Any]:
    refusal = getattr(exc, "refusal", None)
    if refusal is None:
        return {}
    return {"refusal_reason": getattr(getattr(refusal, "reason", None), "value", str(getattr(refusal, "reason", ""))),
            "refusal_roadmap": getattr(refusal, "roadmap", None)}


def _own_environment() -> dict[str, Any]:
    out: dict[str, Any] = {"thread_env": {k: os.environ.get(k) for k in THREAD_VARS}}
    try:
        out["loadavg_at_start"] = os.getloadavg()
    except OSError:  # pragma: no cover
        pass
    try:
        with open("/proc/meminfo") as handle:
            for line in handle:
                if line.startswith("MemAvailable:"):
                    out["memory_available_at_start"] = int(line.split()[1]) * 1024
    except OSError:  # pragma: no cover
        pass
    return out


def main(spec_path: str, out_dir: str) -> int:
    with open(spec_path, encoding="utf-8") as handle:
        spec = json.load(handle)
    threads = spec.get("blas_threads", 1)
    if threads is not None:
        for var in THREAD_VARS:
            os.environ[var] = str(threads)
    log_dir = os.path.join(out_dir, "learner-log")
    os.makedirs(log_dir, exist_ok=True)
    os.environ["AUDIT_LEARNER_LOG_DIR"] = log_dir
    markers = Markers(os.path.join(out_dir, "markers.jsonl"))
    record: dict[str, Any] = {"status": "running", "stages": {}, "fits": [],
                              "worker_env": _own_environment()}
    stage = "import"

    def save() -> None:
        """Rewrite worker.json, so a cell stopped mid-run keeps every finished stage and fit."""
        path = os.path.join(out_dir, "worker.json")
        with open(path + ".tmp", "w", encoding="utf-8") as handle:
            json.dump({**record, "stage_in_progress": stage}, handle, indent=1, default=str)
        os.replace(path + ".tmp", path)

    def finish(status: str, exc: BaseException | None = None) -> int:
        record["status"] = status
        record["failed_stage"] = stage if exc is not None else None
        if exc is not None:
            record["exception"] = {"type": type(exc).__name__, "module": type(exc).__module__,
                                   "message": str(exc)[:4000], **_refusal_fields(exc),
                                   "traceback": traceback.format_exc()[-8000:]}
        save()
        return 0

    try:
        t0 = markers.mark("import", "start")
        harness_root = spec["harness_root"]
        if harness_root not in sys.path:
            sys.path.insert(0, harness_root)
        # Worker processes (n_jobs > 1) unpickle the instrumented learners, so they import too.
        os.environ["PYTHONPATH"] = os.pathsep.join(
            [harness_root, *filter(None, [os.environ.get("PYTHONPATH")])])
        import numpy  # noqa: F401
        import pandas  # noqa: F401
        import cleverly

        from harness import data as datamod
        from harness import learners as learnmod
        from harness import routes as routemod

        record["cleverly_version"] = cleverly.__version__
        record["stages"]["import"] = markers.mark("import", "end") - t0
        save()

        stage = "data"
        t0 = markers.mark("data", "start")
        data_spec = dict(spec["data"])
        family = data_spec.pop("family")
        frame, truth = datamod.make(family, **data_spec)
        record["stages"]["data"] = markers.mark("data", "end", rows=len(frame), cols=frame.shape[1]) - t0
        record["truth"] = truth.summary()
        record["frame_bytes"] = int(frame.memory_usage(deep=True).sum())
        record["design_bytes"] = datamod.design_bytes(frame, truth)
        record["rss_after_data"] = _rss()
        save()

        stage = "build"
        t0 = markers.mark("build", "start")
        truth_name = learnmod.register_truth("cell", frame, truth)
        learners = learnmod.learner_set(
            spec.get("learner", "L0"), truth=truth_name, seed=spec.get("seed", 0),
            catboost_threads=spec.get("catboost_threads", 4),
            instrumented=spec.get("learner", "L0") != "default",
            catboost_iterations=spec.get("catboost_iterations", 500))
        ctx = routemod.Context(frame=frame, truth=truth, learners=learners,
                               options=spec.get("route_options", {}), n_jobs=spec.get("n_jobs", 1),
                               random_state=spec.get("seed", 0),
                               max_memory_bytes=spec.get("max_memory_bytes"))
        build = routemod.resolve(spec["route"], spec.get("route_base_dir"))
        workload = build(ctx)
        if workload.design_bytes is not None:
            record["design_bytes"] = int(workload.design_bytes)
        record["stages"]["build"] = markers.mark("build", "end") - t0
        save()

        limit = spec.get("thread_limit", "default")
        if limit == "default":
            import contextlib

            limiter = contextlib.nullcontext()
        else:
            from cleverly.learners._threads import thread_limit

            limiter = thread_limit(limit)

        with limiter:
            if workload.plan is not None and spec.get("plan", True):
                stage = "plan"
                t0 = markers.mark("plan", "start")
                try:
                    planned = workload.plan()
                except Exception as exc:  # a refusal here is recorded, then the fit runs anyway
                    record["plan_exception"] = {"type": type(exc).__name__, "message": str(exc)[:2000],
                                                "status": classify(exc), **_refusal_fields(exc)}
                    planned = None
                record["stages"]["plan"] = markers.mark("plan", "end") - t0
                save()
                if planned is not None:
                    record["planned"] = {
                        "total_fits": getattr(planned, "total_fits", None),
                        "total_candidate_fits": getattr(planned, "total_candidate_fits", None),
                        "exact": getattr(planned, "exact", None),
                        "min_fits": getattr(planned, "min_fits", None),
                        "folds": getattr(planned, "folds", None),
                        "text": str(planned)[:4000],
                    }

            result = None
            repeats = int(spec.get("repeats", 3))
            import gc

            for k in range(repeats + 1):
                stage = f"fit{k}"
                gc.collect()
                t0 = markers.mark(stage, "start")
                cpu0 = time.process_time()
                result = workload.fit()
                cpu = time.process_time() - cpu0
                t1 = markers.mark(stage, "end")
                calls = learnmod.read_logs(log_dir)
                record["fits"].append({"stage": stage, "cold": k == 0, "wall": t1 - t0, "cpu_self": cpu,
                                       **learnmod.summarize_calls(calls, t0, t1)})
                save()
                if k < repeats:
                    del result
                    result = None
                if spec.get("stop_after_cold") and k == 0:
                    break
                limit = spec.get("warm_limit_s")
                if k == 0 and limit is not None and t1 - t0 > float(limit):
                    record["warm_skipped"] = (f"cold fit {t1 - t0:.0f} s passed warm_limit_s "
                                              f"{float(limit):g} s; class reads from the cold fit")
                    save()
                    break
            if result is not None:
                record["estimates"] = _estimates(result)
            if workload.report is not None and result is not None:
                stage = "report"
                record["report_start_rss"] = _rss()
                t0 = markers.mark("report", "start")
                workload.report(result)
                record["stages"]["report"] = markers.mark("report", "end") - t0
                save()
                if workload.measure is not None:
                    stage = "measure"
                    t0 = markers.mark("measure", "start")
                    record["measured"] = workload.measure(result)
                    record["stages"]["measure"] = markers.mark("measure", "end") - t0
                    save()
            if workload.plot is not None and result is not None:
                stage = "plot"
                t0 = markers.mark("plot", "start")
                workload.plot(result)
                record["stages"]["plot"] = markers.mark("plot", "end") - t0
        return finish("completed")
    except BaseException as exc:  # noqa: BLE001 - every failure is a recorded outcome
        markers.mark(stage, "exception", type=type(exc).__name__)
        return finish(classify(exc), exc)


def _estimates(result: Any) -> Any:
    try:
        frame = result.to_frame()
        return json.loads(frame.to_json(orient="records", default_handler=str))[:200]
    except Exception:  # noqa: BLE001
        return repr(getattr(result, "estimates", result))[:4000]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
