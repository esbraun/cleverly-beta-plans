"""Run one cell in a fresh, bounded subprocess and record it (plan section 4, "Measurement").

The parent launches :mod:`harness.worker`, polls the whole process tree's RSS (the worker and
every child it spawns, CatBoost's native memory included) and ``/dev/shm`` every
``poll_seconds``, attributes each sample to the stage the worker's markers say is running, and
stops the tree at the wall or memory budget. It writes ``<out>/record.json``:

- ``status``: ``completed``, ``refused``, ``memory_guarded`` (a library guard refused),
  ``error``, ``memory_error``, ``timed_out`` (wall budget), ``memory_budget`` (the harness's
  RSS budget), ``killed`` (the worker died without a record, e.g. the kernel OOM killer), or
  ``not_attempted``;
- per stage: wall seconds and the whole-tree peak RSS (absolute) while it ran; the peak above
  the RSS measured after the data stage; ``/dev/shm`` peak growth;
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


def _tree_rss(proc: Any) -> int:
    import psutil

    total = 0
    try:
        procs = [proc, *proc.children(recursive=True)]
    except psutil.Error:
        return 0
    for p in procs:
        try:
            total += p.memory_info().rss
        except psutil.Error:
            pass
    return total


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
    log = open(os.path.join(out_dir, "worker.log"), "w", encoding="utf-8")
    shm0 = _shm_used()
    start = time.time()
    child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, env=env)
    proc = psutil.Process(child.pid)
    markers_path = os.path.join(out_dir, "markers.jsonl")
    offset = 0
    current = "startup"
    peaks: dict[str, int] = {}
    shm_peak = 0
    overall_peak = 0
    stop_reason = None
    while True:
        rss = _tree_rss(proc)
        shm = max(0, _shm_used() - shm0)
        new, offset = _read_markers(markers_path, offset)
        for m in new:
            if m["event"] == "start":
                current = m["stage"]
            elif m["event"] in ("end", "exception"):
                peaks[m["stage"]] = max(peaks.get(m["stage"], 0), rss)
                current = f"after-{m['stage']}"
        peaks[current] = max(peaks.get(current, 0), rss)
        overall_peak = max(overall_peak, rss)
        shm_peak = max(shm_peak, shm)
        if child.poll() is not None:
            break
        elapsed = time.time() - start
        if elapsed > spec["wall_budget_s"]:
            stop_reason = "timed_out"
        elif rss > spec["memory_budget_bytes"]:
            stop_reason = "memory_budget"
        if stop_reason:
            _kill_tree(proc)
            child.wait()
            break
        time.sleep(spec["poll_seconds"])
    log.close()
    new, offset = _read_markers(markers_path, offset)
    elapsed = time.time() - start

    worker_path = os.path.join(out_dir, "worker.json")
    worker: dict[str, Any] = {}
    if os.path.exists(worker_path):
        with open(worker_path, encoding="utf-8") as handle:
            worker = json.load(handle)
    status = stop_reason or worker.get("status") or "killed"
    markers: list[dict[str, Any]] = []
    if os.path.exists(markers_path):
        with open(markers_path, encoding="utf-8") as handle:
            markers = [json.loads(line) for line in handle if line.strip()]
    last_stage = markers[-1]["stage"] if markers else None

    base = worker.get("rss_after_data")
    stage_peaks = {k: {"peak_rss": v, "peak_above_data": (v - base) if base else None}
                   for k, v in peaks.items()}
    fits = worker.get("fits", [])
    for f in fits:
        f["overhead"] = f["wall"] - f["learner_seconds_union"]
        f["peak_rss"] = peaks.get(f["stage"])
        f["peak_above_data"] = (peaks.get(f["stage"], 0) - base) if base else None
        if worker.get("design_bytes"):
            f["peak_above_data_in_designs"] = (f["peak_above_data"] or 0) / worker["design_bytes"]
    warm = [f for f in fits if not f["cold"]]
    record = {
        "cell_id": spec.get("cell_id"),
        "status": status,
        "last_stage": last_stage,
        "elapsed": elapsed,
        "exit_code": child.returncode,
        "peak_rss": overall_peak,
        "shm_peak_growth": shm_peak,
        "rss_after_data": base,
        "design_bytes": worker.get("design_bytes"),
        "frame_bytes": worker.get("frame_bytes"),
        "stages": worker.get("stages", {}),
        "stage_peaks": stage_peaks,
        "fits": fits,
        "warm": {
            "wall": _spread([f["wall"] for f in warm]),
            "learner": _spread([f["learner_seconds_union"] for f in warm]),
            "overhead": _spread([f["overhead"] for f in warm]),
            "peak_above_data": _spread([f["peak_above_data"] for f in warm if f["peak_above_data"] is not None]),
        },
        "cold": fits[0] if fits else None,
        "planned": worker.get("planned"),
        "plan_exception": worker.get("plan_exception"),
        "counted_fits": fits[0]["fit_calls"] if fits else None,
        "exception": worker.get("exception"),
        "estimates": worker.get("estimates"),
        "truth": worker.get("truth"),
        "env": envmod.environment(python),
        "spec": spec,
    }
    if record["planned"] and record["counted_fits"] is not None and record["planned"].get("total_fits"):
        record["planned_vs_counted"] = record["counted_fits"] / record["planned"]["total_fits"]
    with open(os.path.join(out_dir, "record.json"), "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1, default=str)
    shutil.rmtree(os.path.join(out_dir, "learner-log"), ignore_errors=True) if spec.get("drop_logs") else None
    return record


def brief(record: dict[str, Any]) -> str:
    """One line per cell for a terminal."""
    warm = record.get("warm") or {}
    w = (warm.get("wall") or {}).get("median")
    o = (warm.get("overhead") or {}).get("median")
    ln = (warm.get("learner") or {}).get("median")
    gb = record["peak_rss"] / 1024**3 if record.get("peak_rss") else float("nan")
    fmt = lambda x: "-" if x is None else f"{x:.1f}"  # noqa: E731
    return (f"{record.get('cell_id')}: {record['status']} wall={fmt(w)}s learner={fmt(ln)}s "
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
