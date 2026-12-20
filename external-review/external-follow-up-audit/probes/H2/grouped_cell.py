"""Grouped H 1a only. Run under the leased supervisor."""
import gc
from functools import wraps
import hashlib
import json
import os
import signal
import subprocess
import sys
import warnings
from multiprocessing import Pipe
from multiprocessing.connection import Connection
from pathlib import Path

import post as p
import post_main as main

h = p.h
original_rss = h.rss
clock = h.clock
KEYS = tuple(f"h1a-{route}-{kind}-{level}-{n}-100"
             for kind, level, n in (("raw", "L0", 1000), ("cat", "L0", 10000),
                                    ("cat", "L1", 10000))
             for route in ("GL", "GS"))


def configure(key):
    main.require(key in KEYS, key)
    _, route, kind, level, n, _ = key.split("-")
    cell = p.configure("plot_curve" if route == "GS" else "assess", kind, level, int(n), 100)
    h.family = cell["family"] = "surv" if route == "GS" else "long"
    del cell["operation"]
    return dict(cell, key=key)


def memory():
    mem = h.psutil.virtual_memory()
    available = mem.available
    path = Path("/sys/fs/cgroup")
    node = path / Path("/proc/self/cgroup").read_text().strip()[4:]
    while node != path:
        main.require(node.is_relative_to(path), node)
        for name in ("memory.high", "memory.max"):
            file = node / name
            if file.exists() and (limit := file.read_text().strip()) != "max":
                available = min(available, int(limit) - int((node / "memory.current").read_text()))
        node = node.parent
    return available, mem.total


def gate(key):
    hardware = main.hardware()
    cell = configure(key)
    available, total = memory()
    floor = 3*h.GIB + max(h.GIB, 80*h.n*cell["encoded"])
    return dict(key=key, revision=os.environ["GROUP_REV"], hardware=hardware,
                available=available, total=total, floor=floor,
                decision="start" if available >= floor else "hold")


def digest(x):
    return hashlib.sha256(h.np.asarray(x, dtype="<f8").tobytes()).hexdigest()


def unchanged(frame):
    return {k: digest(frame[k]) for k in frame if k != "x99"} | {"index": digest(frame.index)}


def baseline(data):
    enc, = data.encodings
    return dict(names=data.baseline_names, column=enc.column, levels=enc.levels,
                dropped=enc.dropped_level, generated=enc.generated,
                hashes=[digest(col) for col in data.baseline.T])


def instrument(fn):
    @wraps(fn)
    def measured(self, x, *args, **kwargs):
        start = clock()
        try:
            return fn(self, x, *args, **kwargs)
        finally:
            end = clock()
            model = getattr(self, "model", None)
            width = 0 if model is None else (
                len(model.feature_names_) if h.level == "L1" else model.n_features_in_)
            weight = kwargs.get("sample_weight", args[1] if len(args) > 1 else None)
            calls.append([start, end, type(self).__name__, fn.__name__, *map(int, x.shape),
                          int(width), None if weight is None else len(weight)])
    return measured


def work(pipe, key, stage):
    import cleverly
    import numpy
    from threadpoolctl import threadpool_info

    h.cl, h.np, h.meter = cleverly, numpy, instrument
    cell = configure(key)
    raw = cell["kind"] == "raw"

    def sync(msg):
        pipe.send(msg)
        pipe.recv()

    def event(message, category, *args, **kwargs):
        logs.append([clock(), category.__name__, str(message)])

    for i in range(1 if raw or stage == "plan" else 4):
        calls.clear()
        logs = []
        gc.collect()
        sync(("frame", i))
        t = clock()
        frame, design, target, opts = h.inputs()
        numeric_s = clock() - t
        before = unchanged(frame)
        t = clock()
        codes = numpy.random.default_rng(441).permutation(numpy.arange(h.n) % 500)
        if not raw:
            codes //= 10
        frame["x99"] = numpy.array([f"c{v:03}" for v in range(500)])[codes]
        replace_s = clock() - t
        expected = [] if raw else [digest(codes == j) for j in range(1, 50)]
        info = dict(before=before, after=unchanged(frame), expected=expected,
                    labels=digest([int(v[1:]) for v in frame.x99]),
                    levels=sorted(frame.x99.unique().tolist()), target=repr(target),
                    design=repr(design), numeric_s=numeric_s, replace_s=replace_s)
        sync("stop")
        sync(dict(stage="frame", i=i, status="completed", largest=[0, 0], **info))
        row = dict(stage=stage, i=i, status="completed", path="construction")
        study = result = None
        with warnings.catch_warnings():
            warnings.showwarning = event
            sync((stage, i))
            cpu = h.time.process_time()
            start = clock()
            try:
                study = cleverly.CausalStudy(frame, design=design)
                if raw:
                    row["status"] = "unexpected_admission"
                else:
                    row["path"] = stage
                    result = (study.planned_fits if stage == "plan" else study.estimate)(target, **opts)
                end = clock()
            except Exception as error:
                end = clock()
                status = "crashed"
                if isinstance(error, cleverly.CleverlyError):
                    status = "guarded" if type(error).__name__.endswith("MemoryError") else "refused"
                row.update(status=status, error=type(error).__name__, message=str(error))
            cpu_s = h.time.process_time() - cpu
            sync("stop")
        learner = h.union_seconds((a, b) for a, b, *_ in calls)
        row.update(start=start, end=end, wall=end-start, cpu_s=cpu_s, calls=calls, warnings=logs,
                   learner=learner, overhead=end-start-learner,
                   largest=max((x[4:6] for x in calls), key=lambda x: x[0]*x[1], default=[0, 0]),
                   raw_bytes=8*h.n*h.p)
        sync(row)
        sync(("audit", i))
        t = clock()
        evidence = dict(pools=[[v["internal_api"], v["num_threads"]] for v in threadpool_info()])
        if study is not None and not raw:
            evidence["baseline"] = baseline(study.data)
        if result is not None:
            if stage == "plan":
                evidence.update(min=int(result.min_fits), max=int(result.total_fits),
                                exact=bool(result.exact), rendered=str(result))
            else:
                evidence.update(method=result.fitted_method, params=result.parameter_index,
                                estimates={name: float(v.psi) for name, v in result.items()},
                                folds=[[digest(train), digest(test)] for train, test in result.folds])
        sync("stop")
        sync(dict(stage="audit", i=i, wall=clock()-t, status=row["status"], largest=[0, 0],
                  **evidence))
        del frame, study, result, design, target, opts, info
        if row["status"] != "completed":
            break


def sample(root):
    available, total = memory()
    rss, children = original_rss(root)
    main.require(available >= 3*h.GIB and rss < total - 3*h.GIB, "harness_guard")
    try:
        stats["threads"] = max(stats["threads"], root.num_threads())
    except h.psutil.NoSuchProcess:
        pass
    return rss, children


def emit(row):
    print(main.dump(row), flush=True)
    os.fsync(sys.stdout.fileno())


def dispatch(raw, launch):
    for stage in ("plan", "estimate"):
        status, rows = launch(stage)
        main.require(len(rows) == (3 if raw or stage == "plan" else 12), "partial")
        if raw:
            r = rows[1]
            main.require(status == r["status"] == "refused" and r["stage"] == stage
                         and r["path"] == "construction" and r["error"] == "DataError"
                         and not r["calls"] and "covariate 'x99' has 500 levels; encode it yourself "
                         "(target/frequency encoding)" in r["message"], "raw dispatch")
        else:
            main.require(status == "completed", status)
        if stage == "plan":
            main.require(not rows[-2]["calls"], "preview learner")


def run(key):
    started = clock()
    decision = gate(key)
    main.require(decision["decision"] == "start", decision)
    cell = configure(key)
    raw = cell["kind"] == "raw"
    env = p.environment(cell, 1 if raw else 4)
    main.require(p.check_env(env), env)
    emit(dict(env, gate=decision))
    h.rss, stats["threads"] = sample, 0
    peak = 0

    def launch(stage):
        nonlocal peak
        parent, child_end = Pipe()
        with parent, child_end:
            fd = child_end.fileno()
            cmd = [sys.executable, "-B", "-u", __file__, key, stage, str(fd)]
            child = subprocess.Popen(cmd, pass_fds=(fd,), start_new_session=True)
            child_end.close()
            try:
                status, peak, rows, active = p.monitor(child, parent, started, peak, cell, emit)
            finally:
                if child.poll() is None:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    child.wait()
        emit(dict(stage="exit", during=stage, status=status, peak=peak,
                  active=active, returncode=child.returncode, threads=stats["threads"]))
        return status, rows

    dispatch(raw, launch)
    emit(dict(stage="summary", elapsed=clock()-started, peak=peak))


if __name__ == "__main__":
    calls, stats = [], {}
    signal.signal(signal.SIGTERM, h.interrupted)
    if len(sys.argv) == 4:
        with Connection(int(sys.argv[3])) as channel:
            work(channel, sys.argv[1], sys.argv[2])
    else:
        try:
            run(sys.argv[1])
        except ValueError as error:
            if str(error) == "harness_guard":
                emit(dict(stage="stop", status="harness_guard"))
            raise
