"""X190 serial engineering benchmark. See declaration.md for execution and interpretation."""

import argparse
import cProfile
from dataclasses import asdict
from hashlib import sha256
import importlib.metadata
import io
import json
import math
import os
from pathlib import Path
import platform
import pstats
from statistics import median
import subprocess
import sys
import threading
from time import perf_counter

BASE = "6a08da3dad963ac066f1ece5abcb7a0e8b53be9c"
LIMITS = dict.fromkeys(
    ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
     "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"), "1"
)
ATOL = 1e-12
RTOL = 1e-11
NUISANCE = "nuisance_models"
DRAW = "_member_draws"
SURFACES = ("validation", "diagnostics", "sensitivity")
MODES = ("default", "no_refits", "deferred", "preview", "recovery")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same(left, right, path="root"):
    require(type(left) is type(right), f"{path}: type mismatch")
    if isinstance(left, dict):
        require(left.keys() == right.keys(), f"{path}: different keys")
        for key in left:
            same(left[key], right[key], f"{path}.{key}")
    elif isinstance(left, list):
        require(len(left) == len(right), f"{path}: different lengths")
        for i, item in enumerate(left):
            same(item, right[i], f"{path}[{i}]")
    elif isinstance(left, float):
        require(math.isclose(left, right, abs_tol=ATOL, rel_tol=RTOL), f"{path}: {left} vs {right}")
    else:
        require(left == right, f"{path}: {left} vs {right}")


def plain(data):
    return json.loads(json.dumps(data, default=lambda value: value.item(), allow_nan=False))


def snapshot(report):
    def statuses(items):
        return [[item.name, item.status.value] for item in items]

    out = {key: statuses(getattr(report, key).items) for key in SURFACES}
    out.update(passed=report.validation.passed, attention=statuses(report.attention),
               omissions=statuses(report.omissions))
    answers = []
    for surface in (report.validation, report.diagnostics):
        item = surface[NUISANCE]
        payload = item.report
        answers.append(None if payload is None else plain(dict(
            reading=asdict(payload.weight_calibration),
            findings=payload.findings,
            codes=[finding.code for finding in payload._findings()],
        )))
    same(*answers)
    out["answer"] = answers[0]
    return out


def check_full(out, n, planted):
    answer = out["answer"]
    reading = answer["reading"]
    require(reading["reference"] == "redraw" and reading["draws"] == 2000
            and reading["seed"] is not None, "unexpected reference")
    tests = reading["tests"]
    require(len({test["name"] for test in tests}) == len(tests) == 2, "missing members")
    for test in tests:
        require(test["tested"] and test["draws"] == 2000 and test["reference"] == "redraw"
                and sum(g["n"] for g in test["groups"]) == n, "incomplete member")
        same(float((1 + test["exceedances"]) / 2001), test["p_value"])
    if planted:
        require("inverse_weight_finding" in answer["codes"] and any(t["finding"] for t in tests)
                and any(name == NUISANCE for name, status in out["attention"]), "missed planted fault")


def check_deferred(out, full):
    require(out["answer"] is None and out["passed"] is False, "false completion")
    for key in (*SURFACES, "attention", "omissions"):
        expected = full[key]
        if key in ("validation", "diagnostics"):
            require(sum(name == NUISANCE for name, _ in expected) == 1, key)
            expected = [[name, "deferred" if name == NUISANCE else status] for name, status in expected]
        elif key in ("attention", "omissions"):
            expected = [row for row in expected if row[0] != NUISANCE]
            if key == "omissions":
                same([row for row in out[key] if row[0] == NUISANCE], [[NUISANCE, "deferred"]])
            same([row for row in out[key] if row[0] != NUISANCE], expected)
            if key == "attention":
                same(out[key], expected)
            continue
        same(out[key], expected, key)


def check_preview(preview, full, n):
    reading = full["answer"]["reading"]
    members = [[test["name"], n] for test in reading["tests"]]
    expected = dict(n=n, adjustment_width=100, operation="diagnostics.nuisance_models",
                    available=True, members=members, family_size=reading["family_size"],
                    reference="redraw", draws_per_member=2000, work_rows=n*2,
                    unit="indicator_draws", per_reading=n*4000,
                    per_assessment_upper_bound=n*4000, validation_cached=False,
                    nuisance_cached=False, diagnostics_cached=False, cache_budget_bytes=None)
    same({key: preview[key] for key in expected}, expected)


def check_row(row, baseline, job):
    n, planted, mode = job["n"], job["planted"], job["mode"]
    same(row["ate"], baseline["ate"])
    require(math.isfinite(row["ate"]), "invalid estimate")
    full = baseline["reports"]["first"]
    for phase, data in row["phases"].items():
        for model in ("Q", "G"):
            lengths = data["fits"][model]
            if phase == "fit":
                require(len(lengths) == 2 and min(lengths) > 0 and sum(lengths) == n, model)
            else:
                same(lengths, [])
        redraw = phase == "restored" or (phase == "first" and mode != "deferred")
        same([[call["kind"], call["rows"], call["draws"]] for call in data["calls"]],
             [[DRAW, n, 2000]] * (2 if redraw else 0), phase)
    if mode == "preview":
        check_preview(row["preview"], full, n)
    for key, report in row["reports"].items():
        if mode == "deferred" or key == "skip":
            check_deferred(report, full)
        else:
            check_full(report, n, planted)
            same(report, full)


def measure(job, state, save, baseline):
    import psutil
    import numpy as np
    import pandas as pd
    import cleverly as cl
    from cleverly.validation import _weight_calibration as weights
    from cleverly.sensitivity import _balance_bands as bands
    from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from threadpoolctl import threadpool_info

    source = Path(os.environ["PYTHONPATH"]) / "cleverly"
    for module in (cl, weights, bands):
        require(Path(module.__file__).resolve().is_relative_to(source), "wrong library")

    def pools():
        info = [{k: lib[k] for k in ("internal_api", "version", "num_threads")}
                for lib in threadpool_info()]
        require(info and all(lib["num_threads"] == 1 for lib in info), "native thread limit")
        return info

    state["environment"] = dict(
        python=platform.python_version(), arch=platform.machine(), system=platform.system(),
        cpus=os.cpu_count(), usable=len(os.sched_getaffinity(0)), ram=psutil.virtual_memory().total,
        limits={k: os.environ[k] for k in LIMITS}, pools=pools(),
        packages={name: importlib.metadata.version(name) for name in
                  ("numpy", "scipy", "pandas", "scikit-learn", "threadpoolctl", "psutil", "joblib")},
    )
    same(state["environment"]["limits"], LIMITS)
    n, mode = job["n"], job["mode"]
    process = psutil.Process()

    def rss():
        value = process.memory_info().rss
        for child in process.children(recursive=True):
            try:
                value += child.memory_info().rss
            except psutil.NoSuchProcess:
                continue
        return value

    def instrument(module, name):
        original = getattr(module, name)

        def monitored(*args, **kwargs):
            call = dict(kind=name, rows=None, draws=None)
            if name == DRAW:
                call.update(rows=int(args[0].score.size), draws=int(args[1]))
            events["calls"].append(call)
            start = perf_counter()
            try:
                return original(*args, **kwargs)
            finally:
                call["seconds"] = perf_counter() - start

        setattr(module, name, monitored)

    instrument(weights, DRAW)
    instrument(weights, "_case_control_draws")
    instrument(bands, "_smd_null_draws")

    class Q(RegressorMixin, BaseEstimator):
        def fit(self, x, y, sample_weight=None):
            events["fits"]["Q"].append(len(y))
            self.model = LinearRegression().fit(np.asarray(x)[:, :5], y, sample_weight=sample_weight)
            return self

        def predict(self, x):
            return self.model.predict(np.asarray(x)[:, :5])

    class G(ClassifierMixin, BaseEstimator):
        def fit(self, x, y, sample_weight=None):
            events["fits"]["G"].append(len(y))
            self.model = LogisticRegression().fit(np.asarray(x)[:, :5], y, sample_weight=sample_weight)
            self.classes_ = self.model.classes_
            return self

        def predict_proba(self, x):
            if job["planted"]:
                return np.tile([0.8, 0.2], (len(x), 1))
            return self.model.predict_proba(np.asarray(x)[:, :5])

    rng = np.random.default_rng(402)
    cols = [f"x{i}" for i in range(100)]
    frame = pd.DataFrame(rng.normal(size=(n, 100)), columns=cols)
    frame["a"] = rng.integers(2, size=n)
    frame["y"] = .5*frame.a + np.tanh(frame.x1) + rng.uniform(-1, 1, n)
    state["treated"] = int(frame.a.sum())
    params = dict(outcome_learner=Q(), treatment_learner=G(), random_state=402,
                  n_folds=2, n_jobs=1, q_bounds=(-2., 2.5))

    def fit():
        study = cl.CausalStudy(frame, design=cl.PointTreatment(
            outcome="y", treatment="a", adjustment=tuple(cols)))
        return study.identify(cl.ATE(reference=0)).estimate(**params)

    events = {}

    def timed(key, fn, **kwargs):
        nonlocal events
        stop = threading.Event()
        samples = [rss()]
        errors = []

        def sample():
            try:
                while not stop.wait(.02):
                    samples.append(rss())
            except Exception as exc:
                errors.append(exc)

        row["phases"][key] = events = dict(fits={"Q": [], "G": []}, calls=[])
        thread = threading.Thread(target=sample)
        thread.start()
        start = perf_counter()
        try:
            return fn(**kwargs)
        finally:
            wall = perf_counter() - start
            stop.set()
            thread.join()
            samples.append(rss())
            redraw = sum(call["seconds"] for call in events["calls"])
            events.update(seconds=wall, redraw=redraw, remaining=wall-redraw,
                          rss_start=samples[0], rss_end=samples[-1], rss_peak=max(samples),
                          samples=len(samples))
            if errors:
                raise errors[0]

    for i in range(job["reps"]):
        row = dict(index=i, phases={}, reports={})
        state["rows"].append(row)
        result = timed("fit", fit)
        reports = {}
        if mode == "preview":
            row["preview"] = plain(timed("preview", result.assessment_work))
        elif mode == "recovery":
            reports["skip"] = timed("skip", result.assess, include_redraws=False)
            reports["restored"] = timed("restored", result.assess)
            reports["cached"] = timed("cached", result.assess)
        elif mode == "profile":
            profile = cProfile.Profile()
            reports["first"] = timed("first", lambda: profile.runcall(result.assess))
            stream = io.StringIO()
            pstats.Stats(profile, stream=stream).strip_dirs().sort_stats("cumulative").print_stats(32)
            row["profile"] = stream.getvalue()
        else:
            options = {"default": {}, "no_refits": {"include_refits": False},
                       "deferred": {"include_redraws": False}}[mode]
            reports["first"] = timed("first", result.assess, **options)
            reports["cached"] = timed("cached", result.assess, **options)
            first, fit_time = (row["phases"][key]["seconds"] for key in ("first", "fit"))
            row.update(first_minus_fit=first-fit_time, first_over_fit=first/fit_time)
        row["ate"] = float(result["ate"].psi)
        row["reports"] = {key: snapshot(value) for key, value in reports.items()}
        row["pools"] = pools()
        del result, reports
        check_row(row, baseline or state["rows"][0], job)
        save(state)

