"""One continuous-time survival fit in a fresh process, with flushed stage markers (C2 plan 6).

The fixture is C1's: the scaling assessment's ``continuous`` case, seed 20261114, one cause,
horizons 1 and 2, default Cox and propensity libraries, 3 outer and 3 inner folds.  Reports the
wall time of the fit call, incremental RSS (largest VmRSS polled every 50 ms minus VmRSS at the
fit-start marker), ``ru_maxrss``, the output hash (estimates, standard errors and every record
field the plan's contract names), and with the candidate each walk pass's marker.

``--zero-resident`` (candidate only) patches the engine's residency to keep no block.
``--grid-off`` (candidate only) turns the event-support grid off (C2b off).
``--n-jobs K`` runs the walk on K threads (C2c, cleverly-tmle #713 or later).
``--feasibility K`` (candidate only, the 1m cell) records the guard's per-phase prediction, and
after the nuisance end marker allocates and touches the walk's full arrays and the off-grid
array as the walk holds them, then stops after ``K`` blocks of the initial pass.  Each phase's
reading is the peak VmRSS inside its window minus VmRSS at the window's start.
"""
import argparse, hashlib, json, logging, resource, threading, time
import numpy as np
import pandas as pd
from scipy.special import expit

T0 = time.perf_counter()


def vmrss() -> int:
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS:"):
            return int(line.split()[1]) * 1024
    return 0


WINDOW = [0]


def mark(stage: str, **extra) -> None:
    """Print a stage marker with VmRSS now and the largest VmRSS polled since the last marker."""
    now = vmrss()
    since = max(WINDOW[0], now)
    WINDOW[0] = now
    print(json.dumps({"stage": stage, "t": time.perf_counter() - T0, "vmrss": now,
                      "peak_since_last": since, **extra}), flush=True)


def digest(result) -> str:
    h = hashlib.sha256()
    for name, e in result.estimates.items():
        h.update(name.encode())
        h.update(np.float64(e.psi).tobytes())
        h.update(np.float64(e.std_error).tobytes())
    r = result.record
    for f in ("steps", "halvings", "converged", "standardized_score", "initial_psi",
              "bounded_share", "last_time_floor_share", "frozen_share", "off_grid_share", "grid_size"):
        h.update(repr(getattr(r, f)).encode())
    for f in ("p1", "retention_before", "retention_at_time"):
        h.update(np.ascontiguousarray(getattr(r, f)).tobytes())
    return h.hexdigest()


p = argparse.ArgumentParser()
p.add_argument("--n", type=int, required=True)
p.add_argument("--zero-resident", action="store_true")
p.add_argument("--grid-off", action="store_true")
p.add_argument("--feasibility", type=int, default=0)
p.add_argument("--n-jobs", type=int, default=1)
a = p.parse_args()
mark("start")
import importlib.util
import cleverly
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.survival import engine as E

candidate = importlib.util.find_spec("cleverly.survival._chunked") is not None
mark("import", file=cleverly.__file__, sentinel=candidate)
if candidate:
    from cleverly.survival import _chunked

    class Passes(logging.Handler):
        def emit(self, record):
            mark("pass", message=record.getMessage())

    log = logging.getLogger(_chunked.__name__)
    log.setLevel(logging.INFO)
    log.addHandler(Passes())
    if a.zero_resident:
        E.resident_blocks = lambda plan, budget: 0
    if a.grid_off:
        _chunked.REDUCE_GRID = False
    hazards = E.InitialHazards

    def marked_hazards(*args):
        mark("nuisance_end")
        return hazards(*args)

    E.InitialHazards = marked_hazards
    from cleverly.survival import _memory

    check = E.check_memory

    def record_check(estimate, budget):
        # The guard's prediction: no block kept, the walk on the full grid.
        mark("check", phases=estimate.phases, bytes=estimate.bytes)
        return check(estimate, budget)

    E.check_memory = record_check
    run_walk = _chunked.run_walk

    def record_walk(plan, **kwargs):
        # The prediction at the blocks this walk keeps and its grid, which each phase's
        # reading is held to.
        kept = E.resident_blocks(plan, engine.max_memory_bytes) if kwargs.get("resident") is None else kwargs["resident"]
        rows = sum(hi - lo for lo, hi in plan.bounds[:kept])
        phases = _memory.peak_bytes(**plan.shape, resident_rows=rows, resident_blocks=kept).phases
        mark("walk_prediction", phases=phases, kept_blocks=kept, blocks=len(plan.bounds),
             block_rows=plan.bounds[0][1], grid_kept=int(plan.fit.kept.size))
        return run_walk(plan, **kwargs)

    _chunked.run_walk = record_walk
    if a.feasibility:

        class Stop(Exception):
            pass

        held = {}

        def allocate_and_mark(causes, censoring):
            mark("nuisance_end")
            J = len(causes)
            P = 2 * J * 2  # two target times
            width = 2 * J * _memory.OFF_GRID
            E_ = _chunked.LADDER
            mark("arrays_start")
            held["walk"] = np.ones((a.n, P * (4 + 4 * E_)))
            held["masks"] = np.ones((2 * (E_ + 1), a.n), dtype=bool)
            held["off_grid"] = np.ones((a.n, width))
            mark("arrays_end")
            return hazards(causes, censoring)

        E.InitialHazards = allocate_and_mark
        jumps = _chunked.InitialHazards.jumps
        calls = [0]

        def counted(self, lo, hi):
            calls[0] += 1
            if calls[0] > a.feasibility:
                mark("pass0_stop", blocks=a.feasibility, block_rows=hi - lo)
                raise Stop
            return jumps(self, lo, hi)

        _chunked.InitialHazards.jumps = counted
elif a.zero_resident or a.grid_off or a.feasibility:
    raise SystemExit("candidate-only option on the baseline")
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
engine = ContinuousSurvivalTMLE(
    [1.0, 2.0], n_folds=3, learner_folds=3, random_state=20261114, n_jobs=a.n_jobs
)
mark("fixture", M=M)
peak = [0]
stop = threading.Event()


def poll() -> None:
    while not stop.is_set():
        now = vmrss()
        peak[0] = max(peak[0], now)
        WINDOW[0] = max(WINDOW[0], now)
        time.sleep(0.05)


status, error, result = "completed", None, None
base = vmrss()
th = threading.Thread(target=poll, daemon=True)
th.start()
mark("fit_start")
t1 = time.perf_counter()
try:
    result = engine.fit(frame, time="time", event="event", treatment="A", baseline=["W1"])
except Exception as exc:  # recorded, not hidden
    status, error = type(exc).__name__, str(exc)[:400]
    if type(exc).__name__ == "Stop":
        status = "feasibility_stop"
wall = time.perf_counter() - t1
stop.set()
th.join()
peak[0] = max(peak[0], vmrss())
mark("fit_end", status=status)
out = dict(incremental_rss=peak[0] - base,
           ru_maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
done = status == "completed"
print(json.dumps(dict(final=True, n=n, M=M, status=status, error=error, wall=wall,
                      steps=int(result.record.steps) if done else None,
                      halvings=int(result.record.halvings) if done else None,
                      grid_size=int(result.record.grid_size) if done else None,
                      hash=digest(result) if done else None,
                      zero_resident=a.zero_resident, grid_off=a.grid_off,
                      file=cleverly.__file__, **out)), flush=True)
