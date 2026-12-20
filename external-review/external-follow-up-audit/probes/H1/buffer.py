"""One untimed mediation ownership witness. See briefs/H-buffer.md."""
from functools import wraps
import gc
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import sys
import tracemalloc
import warnings
import weakref

import ladder

import numpy as np
import cleverly as cl

ROOT = Path("runs/H-ladder-2")
N, P, SEED = 100_000, 20, 7319
D = 8 * N * (P + 3)
MODULES = {
    "cleverly.data.causal_data": {"_encode_covariates", "from_frame"},
    "cleverly.data.mediation_data": {"from_design"},
    "cleverly.estimators.mediation": {"fit", "_fit_incremental", "_result"},
    "cleverly.estimators._mediation_nuisance": {
        "arm_design", "at", "_fit", "fit_fold", "fit_nuisances",
        "predict_u", "fit_incremental_pseudo",
    },
    "cleverly.estimators._mediation_targeting": {"target_static", "target_incremental"},
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def emit(stage, **fields):
    print(json.dumps(dict(stage=stage, **fields), allow_nan=False), flush=True)


def planted(blocks):
    """Control enters and exits through the same live-frame observer as the fit."""
    return len(blocks)


def arrays(value, source):
    """Direct arrays, small bundles and selected fields, without property calls."""
    if isinstance(value, np.ndarray):
        yield source, value
    elif type(value) in (list, tuple) and len(value) <= 32:
        for j, v in enumerate(value):
            if isinstance(v, np.ndarray):
                yield f"{source}[{j}]", v
    elif type(value).__module__ in MODULES and type(value).__name__ in (
            "MediationData", "CausalData", "_ArmDesign"):
        for name in ("covariates", "_buffer"):
            v = vars(value).get(name)
            if isinstance(v, np.ndarray):
                yield f"{source}.{name}", v


def live(frame, returning):
    yield from arrays(returning, "return")
    while frame is not None:
        module = frame.f_globals.get("__name__", "")
        if module.startswith("cleverly.") or frame.f_code in (planted.__code__, learner_code):
            for key, value in frame.f_locals.items():
                site = f"{module}.{frame.f_code.co_name}:{frame.f_lineno}:{key}"
                yield from arrays(value, site)
        frame = frame.f_back


def binary_code(column, observed):
    if np.array_equal(column, observed):
        return "observed"
    if np.all(column == 0):
        return "zero"
    if np.all(column == 1):
        return "one"
    return None


class Witness:
    def __init__(self, inputs):
        # Only the original, pre-existing input column views are held across events.
        self.a, self.z, self.m, *self.w = inputs
        self.inputs = inputs
        self.best = {}
        self.events = {}

    def count(self, candidates, site):
        # All references to candidates die before returning to the observed code.
        # Count at most one block per owning NumPy allocation. Padded or
        # interleaved representations may be missed. No identity cache across calls.
        baseline, full = {}, {}
        for source, x in candidates:
            if x.ndim != 2 or x.dtype != np.float64 or N not in x.shape:
                continue
            matrix = x if x.shape[0] == N else x.T
            if not P <= matrix.shape[1] <= 2 * (P + 3):
                continue
            owner = x
            while isinstance(owner.base, np.ndarray):
                owner = owner.base
            if not owner.flags.owndata or id(owner) in full:
                continue
            if any(np.shares_memory(owner, c) for c in self.inputs):
                continue
            for start in range(matrix.shape[1] - P + 1):
                w = matrix[:, start:start + P]
                if not all(np.array_equal(w[:, j], c) for j, c in enumerate(self.w)):
                    continue
                # Disallow broadcast, overlap and non-unit-stride tricks. An
                # ordinary row- or column-major rectangular slice is sufficient.
                if not (matrix.flags.c_contiguous or matrix.flags.f_contiguous):
                    continue
                info = dict(source=source, shape=list(matrix.shape), offset=start,
                            owner_bytes=owner.nbytes)
                baseline[id(owner)] = info
                if start >= 3 and np.array_equal(matrix[:, start - 1], self.m):
                    a = binary_code(matrix[:, start - 3], self.a)
                    z = binary_code(matrix[:, start - 2], self.z)
                    if a and z:
                        full[id(owner)] = dict(info, a=a, z=z)
                break
        patterns = {}
        for owner_id, desc in full.items():
            patterns.setdefault((desc["a"], desc["z"]), {})[owner_id] = desc
        same = max(patterns.values(), key=len, default={})
        for label, found in (("baseline", baseline), ("design", full), ("identical", same)):
            if label not in self.best or len(found) > self.best[label]["count"]:
                self.best[label] = dict(site=site, count=len(found), sources=list(found.values()))

    def trace(self, frame, event, arg):
        name = frame.f_code.co_name
        if event == "call":
            module = frame.f_globals.get("__name__", "")
            if (frame.f_code not in (planted.__code__, learner_code)
                    and name not in MODULES.get(module, ())):
                return None
            # Include the assignments and explicit releases inside the two fold paths.
            frame.f_trace_lines = name in ("fit_fold", "fit_incremental_pseudo")
        if event in ("call", "return", "line"):
            key = f"{name}.{event}"
            self.events[key] = self.events.get(key, 0) + 1
            self.count(live(frame, arg if event == "return" else None),
                       f"{key}:{frame.f_lineno}")
        return self.trace


def observe(method):
    """Replace the timing decorator before the original local classes are built."""
    global learner_code

    @wraps(method)
    def learner(self, x, *args, **kwargs):
        calls.append([type(self).__name__, method.__name__, *x.shape])
        return method(self, x, *args, **kwargs)

    learner_code = learner.__code__
    return learner


learner_code = None
calls = []


def observe_once(witness, fn, *args):
    require(sys.gettrace() is None, "unexpected trace hook")
    try:
        sys.settrace(witness.trace)
        value = fn(*args)
        require(sys.gettrace() == witness.trace, "observer detached")
        return value
    finally:
        sys.settrace(None)


def control():
    rng = np.random.default_rng(SEED)
    original = rng.normal(size=(N, P + 3))
    original[:, :2] = rng.integers(2, size=(N, 2))
    column_views = tuple(original.T)
    witness = Witness(column_views)
    original_bytes = original.nbytes
    require(original_bytes == D, "wrong control width")
    tracemalloc.start(1)
    try:
        first = original.copy(order="F")
        blocks = [original, first, first.T, first[:, 3:], original[:N//2].copy(),
                  original[::-1].copy(), np.zeros_like(first)]
        observe_once(witness, planted, blocks)
        counts = [[witness.best[k]["count"] for k in ("baseline", "design")]]
        extra = original.copy()
        extra[0, 2] += 1.0
        blocks.append(extra)
        observe_once(witness, planted, blocks)
        counts.append([witness.best[k]["count"] for k in ("baseline", "design")])
        blocks.pop()
        del extra
        del blocks[4:]  # Remove the three nonmatches before the domain check.
        blocks.extend(original.copy() for _ in range(8))
        observe_once(witness, planted, blocks)
        counts.append([witness.best[k]["count"] for k in ("baseline", "design")])
        require(counts == [[1, 1], [2, 1], [9, 9]], "alias or full-design control")
        tracked = sum(t.domain == np.lib.tracemalloc_domain and t.size == D
                      for t in tracemalloc.take_snapshot().traces)
        require(witness.best["identical"]["count"] == 9, "equal-payload witness")
        require(tracked == 9 and tracemalloc.get_traced_memory()[0] >= 9*D,
                "NumPy payload tracking absent")
        refs = [weakref.ref(x) for x in blocks[1:]]
        del blocks, first
        require(all(r() is None for r in refs) and tracemalloc.get_traced_memory()[0] < D,
                "witness retained candidate")
    finally:
        tracemalloc.stop()
    rolling = Witness(column_views)
    tracemalloc.start(1)
    try:
        for _ in range(9):
            single = original.copy()
            ref = weakref.ref(single)
            observe_once(rolling, planted, [single])
            del single
            require(ref() is None, "retained rolling allocation")
        peak = tracemalloc.get_traced_memory()[1]
        require(D <= peak < 2*D and rolling.best["design"]["count"] == 1,
                "sequential allocations counted together")
    finally:
        tracemalloc.stop()
    emit("control", observed=counts, tracked_full_sized=tracked, released=True,
         rolling_designs=rolling.best["design"]["count"], rolling_peak=peak)


def baseline(route):
    name = ROOT / f"{route}-L0-{N}-{P}.jsonl"
    require(Path(str(name)+".status").read_text().strip() == "0", "unverified input status")
    env, plan, cold, *_, summary = map(json.loads, name.read_text().splitlines())
    require((env["pin"], env["family"], env["level"], env["seed"], env["n"], env["p"],
             env["n_jobs"], env["n_folds"]) == (ladder.PIN, route, "L0", SEED, N, P, 1, 2)
            and plan["exact"] and plan["max"] == cold["actual"] == 20
            and summary["status"] == "completed" and cold["i"] == 0
            and cold["largest_x"] == [N, P+3] and cold["design_bytes"] == D,
            "cold reference mismatch")
    require(env["python"] == platform.python_version()
            and env["os"] == platform.freedesktop_os_release()["PRETTY_NAME"]
            and env["threads"] == ladder.THREADS
            and all(version(k) == v for k, v in env["versions"].items()),
            "environment drift")
    return cold


def inspect_fit(route):
    control_path = ROOT / "buffer-control.jsonl"
    require((ROOT / "buffer-control.status").read_text().strip() == "0"
            and (ROOT / "buffer-control.stderr").stat().st_size == 0, "control exit")
    info, check, done = map(json.loads, control_path.read_text().splitlines())
    require(info["pin"] == ladder.PIN and info["route"] == "control"
            and check["observed"] == [[1, 1], [2, 1], [9, 9]] and check["released"]
            and check["rolling_designs"] == 1 and done["stage"] == "done",
            "control failed")
    cold = baseline(route)
    ladder.np, ladder.cl, ladder.meter = np, cl, observe
    ladder.family, ladder.level, ladder.seed, ladder.n, ladder.p = route, "L0", SEED, N, P
    data, design, target, opts = ladder.inputs()
    names = ("a", "z", "m", *[f"x{j}" for j in range(P)])
    monitor = Witness(tuple(data[name].to_numpy(copy=False) for name in names))

    def estimate():
        study = cl.CausalStudy(data, design=design)
        return study.estimate(target, **opts)

    gc.collect()
    with warnings.catch_warnings(record=True) as logged:
        tracemalloc.start(1)
        try:
            result = observe_once(monitor, estimate)
            require(tracemalloc.is_tracing(), "allocation tracer disabled")
            current, peak = tracemalloc.get_traced_memory()
            del result
        finally:
            tracemalloc.stop()
    fits = [[kind, rows, cols] for kind, method, rows, cols in calls if method == "fit"]
    largest = max(([rows, cols] for _, _, rows, cols in calls), key=lambda x: x[0]*x[1])
    seen = monitor.events
    targeting = "target_static" if route == "med" else "target_incremental"
    require(fits == cold["fits"] and len(calls) == cold["calls"] and largest == cold["largest_x"]
            and seen.get("learner.call") == seen.get("learner.return") == len(calls)
            and seen.get("fit_fold.call") == 2 and seen.get("fit_fold.line", 0) > 0
            and seen.get(targeting+".return") == 1 and seen.get("_result.return") == 1,
            "unmatched call sequence or missed observation phase")
    w = monitor.best["baseline"]["count"]
    d = monitor.best["design"]["count"]
    require(w >= 2 and 1 <= monitor.best["identical"]["count"] <= d <= w and peak >= max(w*N*P*8, d*D),
            "owner positive control missing or trace inconsistent")
    emit("ownership", route=route, events=seen, fits=len(fits), calls=len(calls),
         largest=largest, best=monitor.best, traced_peak=peak, traced_end=current,
         traced_room_for_nine_designs=peak >= 9*D,
         traced_room_for_nine_baselines=peak >= 9*N*P*8,
         warnings=sorted(set(w.category.__name__ for w in logged)))
    require(not logged, "unexpected warning")


if __name__ == "__main__":
    route, = sys.argv[1:]
    require(route in ("control", "med", "imed"), "unknown route")
    mem = ladder.psutil.virtual_memory()
    require(len(os.sched_getaffinity(0)) == 8 and 30*ladder.GIB <= mem.total <= 33*ladder.GIB
            and mem.available >= 5*ladder.GIB, "wrong CPU or memory envelope")
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 13)
            and not tracemalloc.is_tracing() and sys.gettrace() is None
            and os.environ.get("PYTHONHASHSEED") == "0"
            and all(os.environ.get(k) == v for k, v in ladder.THREADS.items()),
            "unexpected interpreter, tracing or thread settings")
    emit("configuration", pin=ladder.PIN, route=route, n=N, p=P, level="L0", seed=SEED,
         design_bytes=D, threads=ladder.THREADS, python=platform.python_version(),
         numpy=np.__version__)
    if route == "control":
        baseline("med")
        baseline("imed")
        control()
    else:
        inspect_fit(route)
    require(sys.gettrace() is None and not tracemalloc.is_tracing(), "unfinished observation")
    emit("done", route=route, pin=ladder.PIN)
