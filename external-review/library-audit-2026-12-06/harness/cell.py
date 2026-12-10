"""Run one cell in a fresh, bounded subprocess and record it (plan section 4, "Measurement").

The parent launches :mod:`harness.worker`, polls the whole process tree's RSS (the worker and
every child it spawns, CatBoost's native memory included) and ``/dev/shm`` every
``poll_seconds``, attributes each sample to the stage the worker's markers say is running, and
stops the tree at the wall or memory budget. It writes ``<out>/record.json``:

- ``status``: ``completed``; ``refused`` (a ``CapabilityError``); ``rejected`` (another
  ``CleverlyError``: the library calls the input or configuration wrong); ``memory_guarded`` (a
  library memory guard); ``error``; ``memory_error``; ``timed_out`` (wall budget);
  ``memory_budget`` (the harness's own stop); ``killed`` (the worker or one of its processes
  died, e.g. under the OOM killer). A stopped cell keeps its finished stages and fits, and
  ``unfinished_fits`` holds the censored time of the fit in progress;
- ``load``: the load average every 5 s and the CPU other processes used during the cell;
  ``loaded`` is true when they averaged half a core or more, and a timing verdict then needs a
  rerun on a quiet machine;
- per stage: wall seconds and the whole-tree peak memory while it ran, from samples assigned by
  the worker's own marker times; RSS, or PSS when ``n_jobs != 1`` so shared pages of worker
  processes count once; the peak above the baseline (the tree's memory at the end of the plan
  stage: data, learners and lazy imports loaded); ``/dev/shm`` growth (machine-wide: a
  concurrent process pollutes it, which ``load`` shows);
- per fit (``fit0`` cold, ``fit1``.. warm): wall, learner seconds (summed and as a union of
  intervals), library overhead = wall - learner union, fit and predict call and row counts;
- the warm median and dispersion (min, max, IQR) of wall, learner time and overhead;
- the planned fit count and the counted fit calls;
- the environment (``env.py``) and the spec.

Usage::

    python -m harness.cell spec.json --out DIR

A spec (JSON) holds: ``cell_id``, ``route``, ``data`` (``family`` plus the generator's keywords),
``learner`` (``L0``, ``L0-donsker``, ``L1``, ``oracle``, ``oracle-known``, ``default``),
``route_options``, ``repeats`` (warm repeats, default 3), ``n_jobs`` (1), ``blas_threads`` (1),
``catboost_threads`` (4), ``thread_limit`` (``"default"`` or an int), ``seed`` (0),
``wall_budget_s`` (3600), ``memory_budget_bytes`` (13 GB), ``max_memory_bytes`` (None),
``plan`` (True), ``profile`` (False: a profiling run is separate from timed runs).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from typing import Any

HARNESS_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULTS: dict[str, Any] = {
    "repeats": 3,
    "n_jobs": 1,
    "blas_threads": 1,
    "catboost_threads": 4,
    "thread_limit": "default",
    "seed": 0,
    "wall_budget_s": 3600,
    "memory_budget_bytes": 13 * 1024**3,
    "max_memory_bytes": None,
    "plan": True,
    "poll_seconds": 0.2,
    "learner": "L0",
    "route_options": {},
}


def _shm_used() -> int:
    try:
        return shutil.disk_usage("/dev/shm").used
    except OSError:
        return 0


def _kill_tree(proc: Any) -> None:
    import psutil

    try:
        children = proc.children(recursive=True)
    except psutil.Error:
        children = []
    for p in [*children, proc]:
        try:
            p.kill()
        except psutil.Error:
            pass


def _read_markers(path: str, offset: int) -> tuple[list[dict[str, Any]], int]:
    if not os.path.exists(path):
        return [], offset
    with open(path, encoding="utf-8") as handle:
        handle.seek(offset)
        chunk = handle.read()
        new_offset = handle.tell()
    lines = chunk.splitlines()
    if chunk and not chunk.endswith("\n"):  # a partial line: read it next time
        new_offset -= len(lines[-1].encode())
        lines = lines[:-1]
    return [json.loads(line) for line in lines if line.strip()], new_offset


def _spread(values: list[float]) -> dict[str, float] | None:
    if not values:
        return None
    ordered = sorted(values)
    q = statistics.quantiles(ordered, n=4) if len(ordered) >= 2 else [ordered[0]] * 3
    return {"median": statistics.median(ordered), "min": ordered[0], "max": ordered[-1],
            "iqr": q[2] - q[0], "n": len(ordered)}


def spec_hash(spec: dict[str, Any]) -> str:
    """A hash of the spec's measurement keys, so a resumed ladder reruns a changed cell."""
    import hashlib

    keep = {k: v for k, v in spec.items() if k not in ("harness_root", "cell_id")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True, default=str).encode()).hexdigest()[:16]


def _tree_memory(proc: Any, pss: bool) -> int:
    """Whole-tree resident memory: summed RSS, or summed PSS (shared pages split, not counted
    once per process) when ``pss``, for cells with worker processes."""
    import psutil

    total = 0
    try:
        procs = [proc, *proc.children(recursive=True)]
    except psutil.Error:
        return 0
    for p in procs:
        try:
            total += p.memory_full_info().pss if pss else p.memory_info().rss
        except psutil.Error:
            pass
    return total


def _tree_cpu(proc: Any) -> float:
    import psutil

    total = 0.0
    try:
        procs = [proc, *proc.children(recursive=True)]
    except psutil.Error:
        return 0.0
    for p in procs:
        try:
            t = p.cpu_times()
            total += t.user + t.system + getattr(t, "children_user", 0.0) + getattr(t, "children_system", 0.0)
        except psutil.Error:
            pass
    return total


def _busy_seconds() -> float:
    import psutil

    t = psutil.cpu_times()
    return t.user + t.system + getattr(t, "nice", 0.0) + getattr(t, "irq", 0.0) + getattr(t, "softirq", 0.0)


def _intervals(markers: list[dict[str, Any]], end: float) -> list[tuple[str, float, float]]:
    """(stage, start, end) from the worker's markers; an unfinished stage ends at ``end``."""
    starts: dict[str, float] = {}
    out = []
    for m in markers:
        if m["event"] == "start":
            starts[m["stage"]] = m["t"]
        elif m["event"] in ("end", "exception") and m["stage"] in starts:
            out.append((m["stage"], starts.pop(m["stage"]), m["t"]))
    out += [(stage, t0, end) for stage, t0 in starts.items()]
    return out


def run_cell(spec: dict[str, Any], out_dir: str, python: str | None = None) -> dict[str, Any]:
    """Run ``spec`` in a fresh worker process, write and return its record."""
    import psutil

    from harness import env as envmod

    spec = {**DEFAULTS, **spec, "harness_root": HARNESS_ROOT}
    os.makedirs(out_dir, exist_ok=True)
    for stale in ("markers.jsonl", "worker.json", "record.json"):
        if os.path.exists(os.path.join(out_dir, stale)):
            os.remove(os.path.join(out_dir, stale))
    shutil.rmtree(os.path.join(out_dir, "learner-log"), ignore_errors=True)
    spec_path = os.path.join(out_dir, "spec.json")
    with open(spec_path, "w", encoding="utf-8") as handle:
        json.dump(spec, handle, indent=1)
    python = python or sys.executable
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join([HARNESS_ROOT, *filter(None, [env.get("PYTHONPATH")])])
    env["PYTHONHASHSEED"] = "0"
    env.setdefault("MPLBACKEND", "Agg")
    command = [python, "-m", "harness.worker", spec_path, out_dir]
    if spec.get("profile"):
        command = [python, "-m", "cProfile", "-o", os.path.join(out_dir, "profile.prof"),
                   "-m", "harness.worker", spec_path, out_dir]
    pss = int(spec.get("n_jobs", 1)) != 1
    log = open(os.path.join(out_dir, "worker.log"), "w", encoding="utf-8")
    shm0 = _shm_used()
    busy0 = _busy_seconds()
    load_samples: list[float] = []
    start = time.time()
    # A new session, so the whole tree can be stopped together and never outlives the parent's
    # stop (the parent kills it on every exit path below).
    child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, env=env,
                             start_new_session=True)
    proc = psutil.Process(child.pid)
    samples: list[tuple[float, int]] = []
    shm_peak = 0
    stop_reason = None
    tree_cpu = 0.0
    last_load = 0.0
    try:
        while True:
            now = time.time()
            mem = _tree_memory(proc, pss)
            tree_cpu = max(tree_cpu, _tree_cpu(proc))
            samples.append((now, mem))
            shm_peak = max(shm_peak, max(0, _shm_used() - shm0))
            if now - last_load >= 5:
                load_samples.append(os.getloadavg()[0])
                last_load = now
            if child.poll() is not None:
                break
            if now - start > spec["wall_budget_s"]:
                stop_reason = "timed_out"
            elif mem > spec["memory_budget_bytes"]:
                stop_reason = "memory_budget"
            if stop_reason:
                break
            time.sleep(spec["poll_seconds"])
    finally:
        if child.poll() is None:
            _kill_tree(proc)
            child.wait()
        log.close()
    end = time.time()
    elapsed = end - start
    other_cpu = max(0.0, (_busy_seconds() - busy0) - tree_cpu) / max(elapsed, 1e-9)

    worker_path = os.path.join(out_dir, "worker.json")
    worker: dict[str, Any] = {}
    if os.path.exists(worker_path):
        with open(worker_path, encoding="utf-8") as handle:
            worker = json.load(handle)
    status = worker.get("status")
    if stop_reason:
        status = stop_reason
    elif status in (None, "running"):
        status = "killed"
    markers: list[dict[str, Any]] = []
    if os.path.exists(os.path.join(out_dir, "markers.jsonl")):
        markers, _ = _read_markers(os.path.join(out_dir, "markers.jsonl"), 0)
    last_stage = markers[-1]["stage"] if markers else None
    intervals = _intervals(markers, end)

    def peak(t0: float, t1: float) -> int | None:
        inside = [m for t, m in samples if t0 <= t <= t1]
        return max(inside) if inside else None

    stage_peaks = {stage: peak(t0, t1) for stage, t0, t1 in intervals}
    # The memory baseline: the tree's memory after the build (data, learners and lazy imports
    # loaded) and before the plan and the fits; the first sample of the first fit if no build.
    base_stage = next((s for s in ("plan", "build") if s in dict((i[0], i) for i in intervals)), None)
    base = None
    if base_stage is not None:
        t_end = next(t1 for s, _, t1 in intervals if s == base_stage)
        before = [m for t, m in samples if t <= t_end]
        base = before[-1] if before else None
    fits = worker.get("fits", [])
    fit_windows = {s: (t0, t1) for s, t0, t1 in intervals if s.startswith("fit")}
    for f in fits:
        f["overhead"] = f["wall"] - f["learner_seconds_union"]
        window = fit_windows.get(f["stage"])
        f["peak_rss"] = peak(*window) if window else None
        f["peak_above_data"] = (f["peak_rss"] - base) if (base and f["peak_rss"]) else None
        if worker.get("design_bytes") and f["peak_above_data"] is not None:
            f["peak_above_data_in_designs"] = f["peak_above_data"] / worker["design_bytes"]
    finished = {f["stage"] for f in fits}
    unfinished = [{"stage": s, "seconds_so_far": t1 - t0, "censored": True}
                  for s, t0, t1 in intervals if s.startswith("fit") and s not in finished]
    warm = [f for f in fits if not f["cold"]]
    overall_peak = max((m for _, m in samples), default=0)
    record = {
        "cell_id": spec.get("cell_id"),
        "group": spec.get("group"),
        "spec_hash": spec_hash(spec),
        "status": status,
        "last_stage": last_stage,
        "elapsed": elapsed,
        "exit_code": child.returncode,
        "memory_measure": "pss" if pss else "rss",
        "peak_rss": overall_peak,
        "shm_peak_growth": shm_peak,
        "baseline_memory": base,
        "baseline_stage": base_stage,
        "design_bytes": worker.get("design_bytes"),
        "frame_bytes": worker.get("frame_bytes"),
        "stages": worker.get("stages", {}),
        "stage_peaks": stage_peaks,
        "fits": fits,
        "unfinished_fits": unfinished,
        "warm": {
            "wall": _spread([f["wall"] for f in warm]),
            "learner": _spread([f["learner_seconds_union"] for f in warm]),
            "overhead": _spread([f["overhead"] for f in warm]),
            "peak_above_data": _spread([f["peak_above_data"] for f in warm if f["peak_above_data"] is not None]),
        },
        "cold": fits[0] if fits else None,
        "planned": worker.get("planned"),
        "plan_exception": worker.get("plan_exception"),
        "warm_skipped": worker.get("warm_skipped"),
        "counted_fits": fits[0]["fit_calls"] if fits else None,
        "exception": worker.get("exception"),
        "estimates": worker.get("estimates"),
        "report_start_rss": worker.get("report_start_rss"),
        "measured": worker.get("measured"),
        "truth": worker.get("truth"),
        "load": {
            "loadavg_samples": load_samples,
            "loadavg_max": max(load_samples, default=None),
            "other_processes_cpu_cores": other_cpu,
            # Another process used half a core or more on average: a timing verdict from this
            # cell needs a rerun on a quiet machine.
            "loaded": other_cpu >= 0.5,
        },
        "worker_env": worker.get("worker_env"),
        "env": envmod.environment(python),
        "spec": spec,
    }
    if record["planned"] and record["counted_fits"] is not None and record["planned"].get("total_fits"):
        record["planned_vs_counted"] = record["counted_fits"] / record["planned"]["total_fits"]
    with open(os.path.join(out_dir, "record.json"), "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1, default=str)
    if spec.get("drop_logs"):
        shutil.rmtree(os.path.join(out_dir, "learner-log"), ignore_errors=True)
    return record


def brief(record: dict[str, Any]) -> str:
    """One line per cell for a terminal."""
    warm = record.get("warm") or {}
    w = (warm.get("wall") or {}).get("median")
    o = (warm.get("overhead") or {}).get("median")
    ln = (warm.get("learner") or {}).get("median")
    gb = record["peak_rss"] / 1024**3 if record.get("peak_rss") else float("nan")
    fmt = lambda x: "-" if x is None else f"{x:.1f}"  # noqa: E731
    flag = " LOADED" if (record.get("load") or {}).get("loaded") else ""
    return (f"{record.get('cell_id')}: {record['status']}{flag} wall={fmt(w)}s learner={fmt(ln)}s "
            f"overhead={fmt(o)}s peak={gb:.2f}GB fits={record.get('counted_fits')} "
            f"planned={(record.get('planned') or {}).get('total_fits')}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("spec")
    parser.add_argument("--out", default=None)
    parser.add_argument("--python", default=None, help="interpreter of the cleverly venv")
    args = parser.parse_args(argv)
    with open(args.spec, encoding="utf-8") as handle:
        spec = json.load(handle)
    out = args.out or tempfile.mkdtemp(prefix=f"audit-{spec.get('cell_id', 'cell')}-")
    record = run_cell(spec, out, args.python)
    print(brief(record))
    print(out)
    return 0 if record["status"] in ("completed", "refused", "memory_guarded") else 1


if __name__ == "__main__":
    sys.exit(main())
