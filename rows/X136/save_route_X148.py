"""X148 scale route: the point TMLE route of the harness, whose report stage saves the result
and then loads it in a fresh subprocess, recording file size, save time, load time and the
loader's own peak RSS in ``<scratch>/save_load.json``.

``route_options``: those of ``harness.routes.point_tmle``, plus ``keep_learners`` (bool) and
``scratch`` (directory for the artifact and the JSON; required).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from harness.routes import Context, Workload, point_tmle

_LOADER = r"""
import sys, time, threading, warnings, psutil
proc = psutil.Process()
from cleverly import load
base = proc.memory_info().rss
peak = [base]
stop = threading.Event()
def poll():
    while not stop.is_set():
        peak[0] = max(peak[0], proc.memory_info().rss)
        time.sleep(0.02)
threading.Thread(target=poll, daemon=True).start()
t = time.perf_counter()
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    result = load(sys.argv[1])
dt = time.perf_counter() - t
s = str(result.summary())
stop.set(); time.sleep(0.05)
peak[0] = max(peak[0], proc.memory_info().rss)
print(dt, peak[0], base, len(w), len(s))
"""


def build(ctx: Context) -> Workload:
    opts = dict(ctx.options)
    scratch = Path(opts.pop("scratch"))
    keep = bool(opts.pop("keep_learners", False))
    inner = point_tmle(Context(ctx.frame, ctx.truth, ctx.learners, opts, ctx.n_jobs,
                               ctx.random_state, ctx.max_memory_bytes))
    fit = inner.fit
    if keep:
        import cleverly  # noqa: F401
        # The route's method is built inside point_tmle; rebuild with keep_learners on.
        from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting, Runtime
        import cleverly as cl
        design = cl.PointTreatment(**ctx.truth.design)
        effect = cl.CausalStudy(ctx.frame, design=design).identify(cl.ATE())
        y = ctx.frame[ctx.truth.design["outcome"]]
        binary = set(y.dropna().unique()) <= {0, 1}
        method = TMLEMethod(
            models=ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                             treatment_learner=ctx.treatment_learner()),
            cross_fitting=CrossFitting(enabled=True), targeting=Targeting(),
            runtime=Runtime(random_state=ctx.random_state, n_jobs=ctx.n_jobs, keep_learners=True))
        fit = lambda: effect.estimate(method)  # noqa: E731

    def report(result):
        scratch.mkdir(parents=True, exist_ok=True)
        path = scratch / f"result-{os.getpid()}.joblib"
        t = time.perf_counter()
        result.save(path)
        save_s = time.perf_counter() - t
        out = subprocess.run([sys.executable, "-c", _LOADER, str(path)], capture_output=True,
                             text=True, check=True)
        load_s, peak, base, n_warn, _ = out.stdout.split()
        frame_bytes = int(ctx.frame.memory_usage(deep=True).sum())
        size = path.stat().st_size
        record = {"file_bytes": size, "frame_bytes": frame_bytes,
                  "file_over_frame": size / frame_bytes, "save_s": save_s,
                  "load_s": float(load_s), "load_peak_rss": int(peak),
                  "load_peak_above_import": int(peak) - int(base),
                  "loader_rss_before_load": int(base), "load_warnings": int(n_warn),
                  "keep_learners": keep}
        with (scratch / "save_load.jsonl").open("a") as handle:
            handle.write(json.dumps(record) + "\n")
        path.unlink()
        return record

    return Workload(plan=inner.plan if not keep else None, fit=fit, report=report)
