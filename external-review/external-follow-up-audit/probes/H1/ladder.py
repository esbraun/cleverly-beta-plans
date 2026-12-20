"""One Linux scale cell. Run from the audit directory per briefs/H-ladder-pilot.md."""
import argparse
import gc
import json
import os
import platform
import signal
import subprocess
import sys
import time
import warnings
from functools import wraps
from importlib.metadata import version
from multiprocessing import Pipe
from multiprocessing.connection import Connection
from pathlib import Path
from statistics import median

import psutil

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
FAMILIES = ("point", "cond", "med", "imed", "shift", "tilt", "long", "surv")
THREADS = dict.fromkeys(("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                         "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS"), "1")
GIB = 2**30
CAP = 3300
POLL = 0.01
clock = time.perf_counter


def union_seconds(intervals):
    """Measure nested or overlapping learner calls only once."""
    end = total = 0.0
    for left, right in sorted(intervals):
        total += max(0.0, right - max(left, end))
        end = max(end, right)
    return total


def agrees(plan, actual):
    return (plan["min"] <= actual <= plan["max"]
            and (not plan["exact"] or actual == plan["max"]))


def controls():
    if union_seconds([(2, 4), (1, 3), (2, 3), (5, 6)]) != 4:
        raise RuntimeError("overlap control failed")
    for exact in (True, False):
        plan = dict(min=4 if exact else 1, max=4, exact=exact)
        if (not agrees(plan, 4) or agrees(plan, 9) or agrees(plan, 0)
                or agrees(plan, 2) == exact):
            raise RuntimeError("fit-count control failed")


def meter(method):
    @wraps(method)
    def measured(self, x, *args, **kwargs):
        left = clock()
        try:
            return method(self, x, *args, **kwargs)
        finally:
            calls.append((left, clock(), type(self).__name__, method.__name__,
                          int(x.shape[0]), int(x.shape[1])))
    return measured


def models():
    from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
    from sklearn.linear_model import LinearRegression, LogisticRegression

    if level == "L1":
        from catboost import CatBoostClassifier, CatBoostRegressor

    def features(x):
        return np.asarray(x)[:, :5] if level == "L0" else x

    predict_args = {} if level == "L0" else {"thread_count": 8}

    class G(ClassifierMixin, BaseEstimator):
        @meter
        def fit(self, x, y, sample_weight=None):
            m = (LogisticRegression(max_iter=500) if level == "L0"
                 else CatBoostClassifier(**cat))
            self.model = m.fit(features(x), y, sample_weight=sample_weight)
            self.classes_ = self.model.classes_
            return self

        @meter
        def predict_proba(self, x):
            return self.model.predict_proba(features(x), **predict_args)

    class Q(RegressorMixin, BaseEstimator):
        @meter
        def fit(self, x, y, sample_weight=None):
            m = LinearRegression() if level == "L0" else CatBoostRegressor(**cat)
            self.model = m.fit(features(x), y, sample_weight=sample_weight)
            return self

        @meter
        def predict(self, x):
            return self.model.predict(features(x), **predict_args)

    return G, Q


def inputs():
    import pandas as pd
    from cleverly.bases import Linear, Modifiers
    from cleverly.interventions import Incremental, Shift
    from scipy.special import expit

    G, Q = models()
    rng = np.random.default_rng(seed)
    cols = tuple(f"x{i}" for i in range(p))
    opts = dict(n_jobs=1, n_folds=2, random_state=seed, outcome_learner=G(), treatment_learner=G())
    spec = dict(outcome="y", treatment="a", adjustment=cols)
    if family in ("point", "long", "surv"):
        data = pd.DataFrame(rng.normal(size=(n, p)), columns=cols)
        data["a"] = rng.integers(2, size=n)
        if family == "point":
            data["y"] = .5 * data.a + np.tanh(data.x1) + rng.uniform(-1, 1, n)
            opts.update(outcome_learner=Q(), q_bounds=(-2., 2.5))
            return data, cl.PointTreatment(**spec), cl.ATE(reference=0), opts

        data["b"] = rng.integers(2, size=n)
        data["y"] = rng.integers(2, size=n)
        data["time"] = rng.integers(1, 3, size=n)
        data["event"] = np.where(data.time == 1, 1, rng.integers(2, size=n))
        data["xpost"] = rng.normal(size=n)
        opts.update(pseudo_learner=Q(), censoring_learner=G())
        arms = {"always": 1, "never": 0}
        if family == "long":
            design = cl.LongitudinalTreatment(outcome="y", baseline=cols, treatment=("a", "b"),
                                              time_varying=((), ("xpost",)))
            target = cl.RegimeContrast(arms, reference="never")
        else:
            design = cl.TimeToEvent(time="time", event="event", treatment="a", baseline=cols,
                                    grid=(1, 2))
            target = cl.RegimeContrast(arms, reference="never", horizons=(2,))
        return data, design, target, opts

    data = pd.DataFrame(rng.uniform(-1, 1, (n, p)), columns=cols)
    a = rng.uniform(0, 5, n) if family == "shift" else rng.binomial(1, expit(.4 * data.x0))
    data["a"] = a
    z = rng.binomial(1, expit(-.4 + a + .5 * data.x0))
    m = .5 * a + .6 * z + .3 * data.x0 + rng.normal(size=n)
    data["y"] = rng.binomial(1, expit(-.8 + .5 * a + .4 * z + .5 * m + .3 * data.x1))
    if family in ("med", "imed"):
        data["z"], data["m"] = z, m
        opts.update(intermediate_learner=G(), pseudo_learner=Q())
        design = cl.MediatedTreatment(**spec, intermediate_confounder="z", mediators=("m",))
        target = (cl.InterventionalMediation() if family == "med" else
                  cl.IncrementalMediation([Incremental(.5), Incremental(2.)]))
        return data, design, target, opts
    if family == "cond":
        opts["outcome_by_arm"] = True
        target = cl.ConditionalContrast(Modifiers(["x0"], domains={"x0": (-1, 1)}),
                                        model=Linear(["x0"]))
    elif family == "shift":
        spec["treatment_kind"] = "continuous"
        target = cl.ModifiedTreatmentPolicyEffect((Shift(0., cap=None), Shift(.25, cap=4.),
                                                    Shift(.5, cap=4.)))
    else:
        target = cl.IncrementalEffect(tuple(Incremental(d) for d in (1., 2., .5)))
    return data, cl.PointTreatment(**spec), target, opts


def worker(pipe, stage):
    data, design, target, opts = inputs()
    for i in range(1 if stage == "plan" else 4):
        calls.clear()
        gc.collect()
        row = dict(stage=stage, i=i, status="completed")
        with warnings.catch_warnings(record=True) as logged:
            pipe.send("start")
            pipe.recv()
            start = clock()
            try:
                study = cl.CausalStudy(data, design=design)
                result = (study.planned_fits(target, **opts) if stage == "plan"
                          else study.estimate(target, **opts))
                end = clock()
            except Exception as exc:
                end = clock()
                status = "crashed"
                if isinstance(exc, cl.CleverlyError):
                    status = "guarded" if type(exc).__name__.endswith("MemoryError") else "refused"
                    row["reason"] = str(exc.refusal.reason)
                row.update(status=status, error=type(exc).__name__, message=str(exc)[:600])
            pipe.send("stop")
            pipe.recv()
        wall = end - start
        learner = union_seconds((left, right) for left, right, *_ in calls)
        fits = [(kind, r, c) for _, _, kind, method, r, c in calls if method == "fit"]
        largest = max(((r, c) for *_, r, c in calls), key=lambda rc: rc[0] * rc[1], default=(0, 0))
        row.update(wall=wall, learner=learner, overhead=wall - learner, fits=fits,
                   actual=len(fits), calls=len(calls), largest_x=largest,
                   warnings=list(dict.fromkeys(w.category.__name__ for w in logged)))
        if stage == "plan" and row["status"] == "completed":
            row.update(min=int(result.min_fits), max=int(result.total_fits), exact=bool(result.exact))
        pipe.send(row)
        pipe.recv()
        if row["status"] != "completed":
            return
        del result, study, logged, row


def rss(root):
    total = children = 0
    try:
        processes = [root, *root.children(recursive=True)]
    except psutil.NoSuchProcess:
        return 0, 0
    for proc in processes:
        try:
            total += proc.memory_info().rss
            children += int(proc is not root)
        except psutil.NoSuchProcess:
            continue
    return total, children


def inspect_worker(child, pipe, stage, plan, emit, started):
    root = psutil.Process(child.pid)
    rows = []
    peak_all = 0
    sample = None
    status = None
    while True:
        pending = pipe.poll(POLL)
        used, children = rss(root)
        peak_all = max(used, peak_all)
        if sample is not None:
            sample["peak"] = max(sample["peak"], used)
            sample["samples"] += 1
            sample["max_children"] = max(sample["max_children"], children)
        if clock() - started >= CAP:
            status = "timed_out"
            break
        mem = psutil.virtual_memory()
        if mem.available < 3 * GIB or used >= mem.total - 3 * GIB:
            status = "harness_guard"
            break
        if not pending:
            if child.poll() is not None:
                break
            continue
        try:
            msg = pipe.recv()
        except (EOFError, ConnectionResetError):
            break
        if msg == "start":
            sample = dict(base=used, peak=used, samples=1, max_children=children)
        elif msg == "stop":
            finished, sample = sample, None
        else:
            row = dict(msg, **finished)
            if stage == "estimate":
                r, c = row["largest_x"]
                unit = 8 * max(n * p, r * c)
                delta = row["peak"] - row["base"]
                row.update(design_bytes=unit, delta=delta, design_equiv=delta / unit,
                           input_equiv=delta / (8 * n * p))
                if row["status"] == "completed":
                    row["agrees"] = agrees(plan, row["actual"])
            emit(row)
            rows.append(row)
        try:
            pipe.send("ok")
        except BrokenPipeError:
            status = "crashed"
            break

    if status is None:
        try:
            rc = child.wait(timeout=max(0, min(30, CAP - (clock() - started))))
        except subprocess.TimeoutExpired:
            status = "timed_out"
        else:
            status = rows[-1]["status"] if rows and rc == 0 else "crashed"
            if status == "completed" and len(rows) != (1 if stage == "plan" else 4):
                status = "crashed"
    if status != "completed":
        emit(dict(stage="stop", during=stage, status=status, peak_process_tree=peak_all,
                  returncode=child.poll(), active_sample=sample))
    return status, rows, peak_all


def launch(stage, plan, emit, started):
    parent, worker_end = Pipe()
    fd = worker_end.fileno()
    cmd = [sys.executable, "-B", "-u", __file__, family, level, str(n), str(p),
           "--worker", stage, "--fd", str(fd)]
    with parent, worker_end:
        child = subprocess.Popen(cmd, start_new_session=True, pass_fds=(fd,))
        worker_end.close()
        try:
            return inspect_worker(child, parent, stage, plan, emit, started)
        finally:
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                child.wait()


def run(emit):
    controls()
    started = clock()
    mem = psutil.virtual_memory()
    cpus = len(os.sched_getaffinity(0))
    packages = ("cleverly", "numpy", "pandas", "scipy", "scikit-learn", "catboost", "psutil")
    emit(dict(stage="environment", pin=PIN, family=family, n=n, p=p, level=level,
              seed=seed, n_jobs=1, n_folds=2, cat=cat if level == "L1" else None,
              threads=THREADS, affinity=cpus, total=mem.total, available=mem.available,
              platform=platform.platform(), os=platform.freedesktop_os_release()["PRETTY_NAME"],
              python=platform.python_version(), versions={k: version(k) for k in packages},
              cap_s=CAP, poll_s=POLL, controls="overlap, bounds, exact count"))
    summary = dict(stage="summary", repeats=0)
    if cpus != 8 or not 30 * GIB <= mem.total <= 33 * GIB:
        return dict(summary, status="wrong_machine")
    if mem.available < 3 * GIB + max(GIB, 10 * 8 * n * p):
        return dict(summary, status="harness_guard")
    status, plans, _ = launch("plan", None, emit, started)
    if status != "completed":
        return dict(summary, status=status, during="plan")
    plan, = plans
    if plan["calls"]:
        return dict(summary, status="unexpected_learner_in_plan")
    status, rows, peak_all = launch("estimate", plan, emit, started)
    summary.update(status=status, during="estimate", elapsed=clock() - started,
                   repeats=sum(r["status"] == "completed" for r in rows),
                   process_tree_peak=peak_all)
    if status == "completed":
        worst = max(rows, key=lambda r: r["peak"])
        summary.update(cold=rows[0]["wall"], peak=worst["peak"], peak_i=worst["i"],
                       design_equiv_at_peak=worst["design_equiv"],
                       max_delta=max(r["delta"] for r in rows),
                       counts_match=all(r["agrees"] for r in rows),
                       warm={k: median(r[k] for r in rows[1:])
                             for k in ("wall", "learner", "overhead")})
    return summary


def interrupted(*_):
    raise SystemExit(143)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=FAMILIES)
    parser.add_argument("level", choices=("L0", "L1"))
    parser.add_argument("n", type=int)
    parser.add_argument("p", type=int)
    parser.add_argument("--worker", choices=("plan", "estimate"), help=argparse.SUPPRESS)
    parser.add_argument("--fd", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    family, level, n, p = args.family, args.level, args.n, args.p
    if sys.platform != "linux" or n < 1 or p < 5:
        parser.error("Linux, positive n and p >= 5 required")
    os.environ.update(THREADS, PYTHONHASHSEED="0", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    seed = 402 if family in ("point", "long", "surv") else 7319
    cat = dict(iterations=500, depth=6, thread_count=8, allow_writing_files=False,
               verbose=0, random_seed=seed)
    if args.worker:
        import numpy as np
        import cleverly as cl

        calls = []
        with Connection(args.fd) as channel:
            worker(channel, args.worker)
    else:
        signal.signal(signal.SIGTERM, interrupted)
        directory = Path("runs/H-ladder-pilot")
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{family}-{level}-{n}-{p}.jsonl"
        with path.open("x", encoding="utf-8") as out:
            def emit(row):
                line = json.dumps(row, allow_nan=False)
                print(line, file=out, flush=True)
                os.fsync(out.fileno())
                print(line, flush=True)

            summary = run(emit)
            emit(summary)
            sys.exit(0 if summary["status"] == "completed" else 1)
