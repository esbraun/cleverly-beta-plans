"""One fixed point-TMLE thread witness. See briefs/H-threads.md before execution."""
import json
import os
import subprocess
import sys
import tempfile
import time
import warnings
from functools import wraps
from importlib.metadata import version
from pathlib import Path

import psutil

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
SEED = 7319
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS")
CELLS = ("blas2", "blas1", "light2", "light1", "cat2", "cat1", "explicit", "default")
CLOCK = time.monotonic_ns
GIB = 2**30


def emit(stage, **data):
    print(json.dumps(dict(stage=stage, **data), allow_nan=False), flush=True)


def pools():
    from threadpoolctl import threadpool_info
    return [[x["prefix"], x["internal_api"], x["num_threads"]] for x in threadpool_info()]


def measure(folder, op, x, configured, invoke):
    from cleverly.learners import get_thread_limit
    pid = os.getpid()
    meta = dict(pid=pid, op=op, shape=list(x.shape), configured=configured,
                limit=get_thread_limit(), pools=pools(),
                env=[os.environ.get(k) for k in THREADS])
    with warnings.catch_warnings(record=True) as ws:
        start = CLOCK()
        main = time.thread_time_ns()
        cpu = time.process_time_ns()
        result = invoke()
        cpu = time.process_time_ns() - cpu
        main = time.thread_time_ns() - main
        end = CLOCK()
    meta.update(start=start, end=end, cpu=cpu, caller=main,
                warnings=sorted({str(w.message)[:200] for w in ws}))
    with (folder / f"{pid}.jsonl").open("a") as f:
        print(json.dumps(meta), file=f)
    return result


def estimate(cell, folder, n, p, jobs, limit, count):
    import cleverly as cl
    import numpy as np
    import pandas as pd
    from cleverly.learners import thread_limit
    from cleverly.utils.parallel import available_cpus
    from sklearn.base import BaseEstimator, ClassifierMixin

    assert "/library/src/" in cl.__file__ and available_cpus() == 8
    rng = np.random.default_rng(SEED)
    cols = tuple(f"x{i}" for i in range(p))
    data = pd.DataFrame(rng.normal(size=(n, p)), columns=cols)
    data["a"] = rng.integers(2, size=n)
    data["y"] = rng.binomial(1, .35 + .12 * data.a + .1 * np.tanh(data.x0))
    study = cl.CausalStudy(data, design=cl.PointTreatment(
        treatment="a", outcome="y", adjustment=cols))

    def cat():
        from catboost import CatBoostClassifier
        return CatBoostClassifier(iterations=64, depth=6, random_seed=SEED,
                                  verbose=0, thread_count=count, allow_writing_files=False)

    class Meter(ClassifierMixin, BaseEstimator):
        def fit(self, X, y, sample_weight=None):
            assert sample_weight is None or np.all(sample_weight == 1)
            self.classes_ = np.array([0, 1])
            if cell.startswith("blas"):
                self.w = np.random.default_rng(SEED).normal(size=(X.shape[1], 2048))
                self.w /= np.sqrt(X.shape[1])

                def train():
                    h = np.tanh(X @ self.w)
                    gram = h.T @ h
                    self.beta = np.linalg.solve(gram + 50 * np.eye(2048), h.T @ (y - .5))
                measure(folder, "fit", X, None, train)
            else:
                if cell.startswith("light"):
                    from lightgbm import LGBMClassifier
                    self.model = LGBMClassifier(n_estimators=128, max_depth=6, n_jobs=count,
                                                random_state=SEED, verbosity=-1)
                    self.setting = self.model.get_params()["n_jobs"]
                else:
                    self.model = cat()
                    self.setting = self.model.get_params()["thread_count"]
                measure(folder, "fit", X, self.setting,
                        lambda: self.model.fit(X, y, sample_weight=sample_weight))
                self.classes_ = self.model.classes_
            return self

        def predict_proba(self, X):
            def predict():
                if cell.startswith("blas"):
                    prob = np.clip(.5 + np.tanh(X @ self.w) @ self.beta, .05, .95)
                    return np.column_stack((1 - prob, prob))
                if cell.startswith("cat"):
                    return self.model.predict_proba(X, thread_count=count)
                return self.model.predict_proba(X)
            return measure(folder, "predict", X, getattr(self, "setting", None), predict)

    last = {}
    if jobs == 1:
        # Keep the public learner type and cloning path. Only the paired intervention
        # supplies the missing prediction keyword. Retain one input for a separate replay.
        from catboost import CatBoostClassifier
        original = CatBoostClassifier.predict_proba
        fit = CatBoostClassifier.fit

        @wraps(fit)
        def traced_fit(self, X, *a, **kw):
            return measure(folder, "fit", X, self.get_params()["thread_count"],
                           lambda: fit(self, X, *a, **kw))

        @wraps(original)
        def traced_predict(self, X, *a, **kw):
            assert not a and "thread_count" not in kw
            if cell == "explicit":
                kw["thread_count"] = 1
            last.update(model=self, X=X, kw=kw)
            return measure(folder, "predict", X, kw.get("thread_count", -1),
                           lambda: original(self, X, **kw))

        CatBoostClassifier.fit = traced_fit
        CatBoostClassifier.predict_proba = traced_predict
        make = cat
    else:
        make = Meter

    before = pools()
    with warnings.catch_warnings(record=True) as ws:
        study.estimate(cl.ATE(reference=0), n_folds=4, n_jobs=jobs, threads_per_fit=limit,
                       treatment_learner=make(), outcome_learner=make(), random_state=SEED)
    after = pools()
    if jobs == 1:
        CatBoostClassifier.fit = fit
        CatBoostClassifier.predict_proba = original

        def replay():
            for _ in range(256):
                original(last["model"], last["X"], **last["kw"])

        with thread_limit(1):
            measure(folder, "replay", last["X"], last["kw"].get("thread_count", -1), replay)
    (folder / "parent.json").write_text(json.dumps(dict(
        pid=os.getpid(), before=before, after=after,
        warnings=sorted({str(w.message)[:200] for w in ws}))))


def summarize(rows):
    """Sum CPU once per process and divide by the union of callback wall intervals."""
    events = sorted([(r["start"], 1) for r in rows] + [(r["end"], -1) for r in rows])
    prev = active = peak = union = overlap = 0
    for t, change in events:
        if active:
            union += t - prev
        if active > 1:
            overlap += t - prev
        active += change
        peak = max(peak, active)
        prev = t
    return dict(calls=len(rows), peak=peak, overlap_s=overlap / 1e9, wall_s=union / 1e9,
                effective=sum(r["cpu"] for r in rows) / union,
                caller=sum(r["caller"] for r in rows) / union)


def common_cpu(rows, samples, op):
    """Conservative CPU rates while two distinct workers execute the same operation."""
    tick = 1 / os.sysconf("SC_CLK_TCK")
    calls = [r for r in rows if r["op"] == op]
    out = []
    for i, a in enumerate(calls):
        for b in calls[:i]:
            if a["pid"] == b["pid"]:
                continue
            start, end = max(a["start"], b["start"]), min(a["end"], b["end"])
            if end - start < 150_000_000:
                continue
            ids = [a["pid"], b["pid"]]
            both = [(t, u, c) for t, u, c in samples
                    if start <= t <= u <= end and all(pid in c for pid in ids)]
            if len(both) < 2:
                continue
            wall = (both[-1][1] - both[0][0]) / 1e9
            if wall < .12:
                continue
            rates = [max(0., both[-1][2][pid] - both[0][2][pid] - 2*tick) / wall for pid in ids]
            out.append(dict(pids=ids, start=both[0][0], wall_s=wall, lower=rates, total=sum(rates)))
    return out


def monitor(child):
    root = psutil.Process()
    samples = []
    peak = 0
    while child.poll() is None:
        t = CLOCK()
        rss = 0
        cpus = {}
        for proc in [root, *root.children(recursive=True)]:
            try:
                rss += proc.memory_info().rss
                c = proc.cpu_times()
                cpus[proc.pid] = c.user + c.system
            except psutil.NoSuchProcess:
                pass
        samples.append((t, CLOCK(), cpus))
        peak = max(peak, rss)
        if rss >= 3 * GIB or psutil.virtual_memory().available < 3 * GIB:
            child.kill()
            child.wait()
            emit("stop", peak_rss=peak, samples=len(samples))
            raise SystemExit(77)
        time.sleep(.01)
    return samples, peak


def main():
    cell = sys.argv[1]
    assert cell in CELLS
    n, p = (8192, 128) if cell.startswith("blas") else (32000, 24)
    jobs = 1 if cell in ("explicit", "default") else 2
    limit = None if cell == "blas2" else 1
    count = 2 if cell.endswith("2") else 1
    if len(sys.argv) == 3:
        estimate(cell, Path(sys.argv[2]), n, p, jobs, limit, count)
        return
    assert sys.version_info[:2] == (3, 13) and len(os.sched_getaffinity(0)) == 8
    assert all(os.environ[k] == "1" for k in THREADS)
    assert "CLEVERLY_THREAD_LIMIT" not in os.environ
    assert version("lightgbm") == "4.7.0" and version("catboost") == "1.2.10"
    assert psutil.virtual_memory().available >= 5 * GIB
    env = os.environ.copy()
    if cell.startswith("blas"):
        env["OPENBLAS_NUM_THREADS"] = "2"
    synthetic = [dict(start=0, end=10**9, pid=i, cpu=10**9, caller=10**9, op="fit")
                 for i in (1, 2)]
    check = summarize(synthetic)
    assert check["effective"] == check["peak"] == 2 and check["overlap_s"] == 1
    planted = [(0, 0, {1: 0, 2: 0}), (10**9, 10**9, {1: 1, 2: 1})]
    assert common_cpu(synthetic, planted, "fit")[0]["total"] > 1.8
    predictions = [dict(r, op="predict") for r in synthetic]
    fast = [(0, 0, {1: 0, 2: 0}), (10**9, 10**9, {1: 2, 2: 2})]
    assert common_cpu(predictions, fast, "predict")[0]["total"] > 2.25
    for other in (synthetic[1], dict(predictions[1], op="replay"), dict(predictions[1], pid=1)):
        assert not common_cpu([predictions[0], other], fast, "predict")
    inside = [(0, 0, {1: 0, 2: 0}), (149_000_000, 149_000_000, {1: .2, 2: .2})]
    assert not common_cpu([predictions[0], dict(predictions[1], end=149_000_000)],
                          inside, "predict")
    assert not common_cpu(predictions, [fast[0], (119_000_000, 119_000_000, {1: .2, 2: .2})],
                          "predict")
    assert not common_cpu(predictions, [fast[0], (10**9, 10**9 + 1, fast[1][2])], "predict")
    planted[1][2][2] = 0
    assert common_cpu(synthetic, planted, "fit")[0]["total"] < 1
    assert common_cpu(predictions, planted, "predict")[0]["total"] < 1
    synthetic[1].update(start=10**9, end=2*10**9)
    assert summarize(synthetic)["peak"] == summarize(synthetic)["effective"] == 1
    assert not common_cpu(synthetic, planted, "fit")

    emit("design", cell=cell, pin=PIN, seed=SEED, n=n, p=p, jobs=jobs, folds=4,
         threads_per_fit=limit, expected_fit_ceiling=count, expected_fits=8,
         expected_predict_ceiling=8 if cell == "default" else count,
         env={k: env[k] for k in THREADS}, hz=os.sysconf("SC_CLK_TCK"),
         versions={k: version(k) for k in ("lightgbm", "catboost", "threadpoolctl", "joblib")})
    with tempfile.TemporaryDirectory() as d:
        child = subprocess.Popen([sys.executable, "-B", "-u", __file__, cell, d],
                                 env=env, stdout=sys.stderr)
        samples, peak = monitor(child)
        rows = sorted([json.loads(line) for f in Path(d).glob("*.jsonl")
                       for line in f.read_text().splitlines()], key=lambda r: r["start"])
        emit("events", rows=rows, samples=len(samples), peak_tree_rss=peak, exit=child.returncode)
        if child.returncode:
            raise SystemExit(child.returncode)
        parent = json.loads((Path(d) / "parent.json").read_text())

    fits = [r for r in rows if r["op"] == "fit"]
    workers = sorted({r["pid"] for r in rows})
    by_worker = {pid: {op: summarize(subset) for op in ("fit", "predict", "replay")
                       if (subset := [r for r in rows if r["pid"] == pid and r["op"] == op])}
                 for pid in workers}
    by_op = {op: summarize(subset) for op in ("fit", "predict", "replay")
             if (subset := [r for r in rows if r["op"] == op])}
    emit("summary", cell=cell, parent=parent, workers=by_worker, aggregate=by_op,
         common=common_cpu(rows, samples, "fit"),
         common_predict=common_cpu(rows, samples, "predict"))
    assert len(fits) == 8 and len(workers) == jobs and "predict" in by_op
    assert (parent["pid"] in workers) == (jobs == 1)
    assert all("fit" in ops and "predict" in ops for ops in by_worker.values())
    assert all(summarize([r for r in rows if r["pid"] == pid])["peak"] == 1 for pid in workers)
    assert all(r["limit"] == limit for r in rows)
    assert all(r["env"] == [env[k] for k in THREADS] for r in rows)


if __name__ == "__main__":
    main()
