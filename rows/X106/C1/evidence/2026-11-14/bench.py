"""One continuous-time survival fit in a fresh process, with flushed stage markers.

The fixture is the scaling assessment's ``continuous`` case (estimators/probe.py at the
assessment's revision): seed 20261114, one cause, horizons 1 and 2, default Cox and propensity
libraries, 3 outer and 3 inner folds.  Modes:

- ``untraced``: ``fit(frame, ...)``; a thread polls ``VmRSS`` every 50 ms; reports wall time of
  the call, incremental RSS (max polled VmRSS minus VmRSS at the fit-start marker) and
  ``ru_maxrss``.
- ``traced``: builds the container outside the window, then ``tracemalloc`` around
  ``fit_data``; reports the traced peak above the window start.

Either mode records the candidate's own prediction when the arm has the guard (captured by
wrapping ``engine.check_memory``), ``cleverly.__file__`` and the sentinel.
"""
import argparse, json, os, resource, threading, time
import numpy as np
import pandas as pd
from scipy.special import expit

T0 = time.perf_counter()


def vmrss() -> int:
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) * 1024
    return 0


def mark(stage: str, **extra) -> None:
    print(json.dumps({"stage": stage, "t": time.perf_counter() - T0, "vmrss": vmrss(), **extra}), flush=True)


p = argparse.ArgumentParser()
p.add_argument("--n", type=int, required=True)
p.add_argument("--mode", choices=("untraced", "traced"), default="untraced")
a = p.parse_args()
mark("start")
import cleverly
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.survival import engine as E

mark("import", file=cleverly.__file__,
     sentinel=hasattr(ContinuousSurvivalTMLE([1.0]), "max_memory_bytes"))
n = a.n
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4))
treatment = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
_ = rng.binomial(1, expit(-0.4 + 0.5 * treatment + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
event_time = rng.exponential(1 / np.exp(-1 + 0.3 * w[:, 0] - 0.4 * treatment))
drop = rng.exponential(1 / 0.15, size=n)
t = np.minimum(event_time, drop)
event = (event_time <= drop).astype(int)
frame = pd.DataFrame({"time": t, "event": event, "A": treatment, "W1": w[:, 0]})
M = int(np.unique(t[t <= 2.0]).size)
engine = ContinuousSurvivalTMLE([1.0, 2.0], n_folds=3, learner_folds=3, random_state=20261114)
predicted = {}
if hasattr(E, "check_memory"):
    original = E.check_memory

    def capture(estimate, budget):
        predicted.update(bytes=estimate.bytes, phase=estimate.phase)
        mark("check", predicted=estimate.bytes, phase=estimate.phase)
        return original(estimate, budget)

    E.check_memory = capture
mark("fixture", M=M)
peak = [0]
stop = threading.Event()


def poll() -> None:
    while not stop.is_set():
        peak[0] = max(peak[0], vmrss())
        time.sleep(0.05)


status, error = "completed", None
if a.mode == "traced":
    import tracemalloc
    from cleverly.survival.data import ContinuousSurvivalData
    data = ContinuousSurvivalData(t, event, treatment, w[:, :1].copy(),
                                  ("time", "event", "A", "W1"), None, "pandas")
    tracemalloc.start()
    start_traced = tracemalloc.get_traced_memory()[0]
    mark("fit_start")
    t1 = time.perf_counter()
    try:
        result = engine.fit_data(data)
    except Exception as exc:  # recorded, not hidden
        status, error = type(exc).__name__, str(exc)[:400]
    wall = time.perf_counter() - t1
    traced = tracemalloc.get_traced_memory()[1] - start_traced
    tracemalloc.stop()
    mark("fit_end", status=status)
    out = dict(traced=traced)
else:
    base = vmrss()
    th = threading.Thread(target=poll, daemon=True)
    th.start()
    mark("fit_start")
    t1 = time.perf_counter()
    try:
        result = engine.fit(frame, time="time", event="event", treatment="A", baseline=["W1"])
    except Exception as exc:
        status, error = type(exc).__name__, str(exc)[:400]
    wall = time.perf_counter() - t1
    stop.set()
    th.join()
    peak[0] = max(peak[0], vmrss())
    mark("fit_end", status=status)
    out = dict(incremental_rss=peak[0] - base,
               ru_maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
steps = int(result.record.steps) if status == "completed" else None
print(json.dumps(dict(final=True, n=n, M=M, mode=a.mode, status=status, error=error, wall=wall,
                      steps=steps, predicted=predicted.get("bytes"), phase=predicted.get("phase"),
                      file=cleverly.__file__, **out)), flush=True)
