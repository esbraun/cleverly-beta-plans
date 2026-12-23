"""X190 serial engineering benchmark. See declaration.md for execution and interpretation."""

import argparse
import cProfile
import importlib.metadata
import io
import json
import math
import os
import platform
import pstats
import subprocess
import sys
import threading
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import perf_counter

BASE = "6a08da3dad963ac066f1ece5abcb7a0e8b53be9c"
LIMITS = dict.fromkeys(
    (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "BLIS_NUM_THREADS",
    ),
    "1",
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
        require(
            math.isclose(left, right, abs_tol=ATOL, rel_tol=RTOL),
            f"{path}: {left} vs {right}",
        )
    else:
        require(left == right, f"{path}: {left} vs {right}")


def plain(data):
    return json.loads(
        json.dumps(data, default=lambda value: value.item(), allow_nan=False)
    )


def snapshot(report):
    def statuses(items):
        return [[item.name, item.status.value] for item in items]

    out = {key: statuses(getattr(report, key).items) for key in SURFACES}
    out.update(
        passed=report.validation.passed,
        attention=statuses(report.attention),
        omissions=statuses(report.omissions),
    )
    answers = []
    for surface in (report.validation, report.diagnostics):
        item = surface[NUISANCE]
        payload = item.report
        answers.append(
            None
            if payload is None
            else plain(
                {
                    "reading": asdict(payload.weight_calibration),
                    "findings": payload.findings,
                    "codes": [finding.code for finding in payload._findings()],
                }
            )
        )
    same(*answers)
    out["answer"] = answers[0]
    return out


def check_full(out, n, planted):
    answer = out["answer"]
    reading = answer["reading"]
    require(
        reading["reference"] == "redraw"
        and reading["draws"] == 2000
        and reading["seed"] == 402,
        "unexpected reference",
    )
    tests = reading["tests"]
    require(len({test["name"] for test in tests}) == len(tests) == 2, "missing members")
    for test in tests:
        require(
            test["tested"]
            and test["draws"] == 2000
            and test["reference"] == "redraw"
            and sum(g["n"] for g in test["groups"]) == n,
            "incomplete member",
        )
        same(float((1 + test["exceedances"]) / 2001), test["p_value"])
    if planted:
        for test, target in zip(
            sorted(tests, key=lambda t: t["groups"][0]["lower"]),
            (0.2, 0.8),
            strict=True,
        ):
            require(len(test["groups"]) <= 2, "split constant scores")
            for group in test["groups"]:
                same([group["lower"], group["upper"]], [target, target])
        require(
            "inverse_weight_finding" in answer["codes"]
            and any(t["finding"] for t in tests)
            and any(name == NUISANCE for name, status in out["attention"]),
            "missed planted fault",
        )


def check_deferred(out, full):
    require(out["answer"] is None and out["passed"] is False, "false completion")
    for key in (*SURFACES, "attention", "omissions"):
        expected = full[key]
        if key in ("validation", "diagnostics"):
            require(sum(name == NUISANCE for name, _ in expected) == 1, key)
            expected = [
                [name, "deferred" if name == NUISANCE else status]
                for name, status in expected
            ]
        elif key in ("attention", "omissions"):
            expected = [row for row in expected if row[0] != NUISANCE]
            if key == "omissions":
                same(
                    [row for row in out[key] if row[0] == NUISANCE],
                    [[NUISANCE, "deferred"]],
                )
            same([row for row in out[key] if row[0] != NUISANCE], expected)
            if key == "attention":
                same(out[key], expected)
            continue
        same(out[key], expected, key)


def check_preview(preview, full, n):
    reading = full["answer"]["reading"]
    members = [[test["name"], n] for test in reading["tests"]]
    expected = {
        "n": n,
        "adjustment_width": 100,
        "operation": "diagnostics.nuisance_models",
        "available": True,
        "members": members,
        "family_size": reading["family_size"],
        "reference": "redraw",
        "draws_per_member": 2000,
        "work_rows": n * 2,
        "unit": "indicator_draws",
        "per_reading": n * 4000,
        "per_assessment_upper_bound": n * 4000,
        "validation_cached": False,
        "nuisance_cached": False,
        "diagnostics_cached": False,
        "cache_budget_bytes": None,
        "reuse": "cold",
        "may_fit_augmentation": False,
        "skip_call": "result.assess(include_redraws=False)",
    }
    same({key: preview[key] for key in expected}, expected)


def check_row(row, baseline, job):
    n, planted, mode = job["n"], job["planted"], job["mode"]
    expected = {
        "preview": ["preview"],
        "profile": ["first"],
        "recovery": ["skip", "restored", "cached"],
    }.get(mode, ["first", "cached"])
    same(list(row["phases"]), ["fit", *expected])
    same(list(row["reports"]), [] if mode == "preview" else expected)
    same(row["ate"], baseline["ate"])
    require(math.isfinite(row["ate"]), "invalid estimate")
    full = baseline["reports"]["first"]
    for phase, data in row["phases"].items():
        for model in ("Q", "G"):
            lengths = data["fits"][model]
            if phase == "fit":
                require(
                    len(lengths) == 2 and min(lengths) > 0 and sum(lengths) == n, model
                )
            else:
                same(lengths, [])
        redraw = phase == "restored" or (phase == "first" and mode != "deferred")
        same(
            [[call["kind"], call["rows"], call["draws"]] for call in data["calls"]],
            [[DRAW, n, 2000]] * (2 if redraw else 0),
            phase,
        )
    if mode == "preview":
        check_preview(row["preview"], full, n)
    for key, report in row["reports"].items():
        if mode == "deferred" or key == "skip":
            check_deferred(report, full)
        else:
            check_full(report, n, planted)
            same(report, full)


def checked_estimate(value):
    estimate = float(value)
    require(math.isfinite(estimate), f"invalid estimate {estimate!r}")
    return estimate


def measure(job, state, save, baseline):
    import cleverly as cl
    import numpy as np
    import pandas as pd
    import psutil
    from cleverly.sensitivity import _balance_bands as bands
    from cleverly.validation import _weight_calibration as weights
    from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from threadpoolctl import threadpool_info

    source = Path(os.environ["PYTHONPATH"]) / "cleverly"
    for module in (cl, weights, bands):
        require(Path(module.__file__).resolve().is_relative_to(source), "wrong library")

    def pools():
        info = [
            {k: lib[k] for k in ("internal_api", "version", "num_threads")}
            for lib in threadpool_info()
        ]
        require(
            info and all(lib["num_threads"] == 1 for lib in info), "native thread limit"
        )
        return info

    state["environment"] = {
        "python": platform.python_version(),
        "arch": platform.machine(),
        "system": platform.system(),
        "cpus": os.cpu_count(),
        "usable": len(os.sched_getaffinity(0)),
        "ram": psutil.virtual_memory().total,
        "limits": {k: os.environ[k] for k in LIMITS},
        "pools": pools(),
        "packages": {
            name: importlib.metadata.version(name)
            for name in (
                "numpy",
                "scipy",
                "pandas",
                "scikit-learn",
                "threadpoolctl",
                "psutil",
                "joblib",
            )
        },
    }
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
            call = {"kind": name, "rows": None, "draws": None}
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
            self.model = LinearRegression().fit(
                np.asarray(x)[:, :5], y, sample_weight=sample_weight
            )
            return self

        def predict(self, x):
            return self.model.predict(np.asarray(x)[:, :5])

    class G(ClassifierMixin, BaseEstimator):
        def fit(self, x, y, sample_weight=None):
            events["fits"]["G"].append(len(y))
            self.model = LogisticRegression().fit(
                np.asarray(x)[:, :5], y, sample_weight=sample_weight
            )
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
    frame["y"] = 0.5 * frame.a + np.tanh(frame.x1) + rng.uniform(-1, 1, n)
    state["treated"] = int(frame.a.sum())
    params = {
        "outcome_learner": Q(),
        "treatment_learner": G(),
        "random_state": 402,
        "n_folds": 2,
        "n_jobs": 1,
        "q_bounds": (-2.0, 2.5),
    }

    def fit():
        study = cl.CausalStudy(
            frame,
            design=cl.PointTreatment(
                outcome="y", treatment="a", adjustment=tuple(cols)
            ),
        )
        return study.identify(cl.ATE(reference=0)).estimate(**params)

    events = {}

    def timed(key, fn, **kwargs):
        nonlocal events
        stop = threading.Event()
        samples = [rss()]
        errors = []

        def sample():
            try:
                while not stop.wait(0.02):
                    samples.append(rss())
            except (OSError, psutil.Error) as exc:
                errors.append(exc)

        row["phases"][key] = events = {"fits": {"Q": [], "G": []}, "calls": []}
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
            events.update(
                seconds=wall,
                redraw=redraw,
                remaining=wall - redraw,
                rss_start=samples[0],
                rss_end=samples[-1],
                rss_peak=max(samples),
                samples=len(samples),
            )
            if errors:
                raise errors[0]

    for i in range(job["reps"]):
        row = {"index": i, "phases": {}, "reports": {}}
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
            reports["first"] = timed(
                "first", lambda pr=profile, call=result.assess: pr.runcall(call)
            )
            stream = io.StringIO()
            pstats.Stats(profile, stream=stream).strip_dirs().sort_stats(
                "cumulative"
            ).print_stats(32)
            row["profile"] = stream.getvalue()
        else:
            options = {
                "default": {},
                "no_refits": {"include_refits": False},
                "deferred": {"include_redraws": False},
            }[mode]
            reports["first"] = timed("first", result.assess, **options)
            reports["cached"] = timed("cached", result.assess, **options)
            first, fit_time = (
                row["phases"][key]["seconds"] for key in ("first", "fit")
            )
            row.update(
                first_minus_fit=first - fit_time, first_over_fit=first / fit_time
            )
        row["ate"] = checked_estimate(result["ate"].psi)
        row["reports"] = {key: snapshot(value) for key, value in reports.items()}
        row["pools"] = pools()
        del result, reports
        check_row(row, baseline or state["rows"][0], job)
        save(state)


def schedule(stage):
    yield {
        "name": "H2",
        "revision": "base",
        "mode": "profile",
        "n": 10000,
        "planted": False,
        "reps": 1,
    }
    for group in ("smoke", "full"):
        for revision in ("base", "candidate"):
            for planted in (False, True):
                cell = "fault" if planted else "H1"
                n = 2000 if group == "smoke" else (10000 if planted else 100000)
                for mode in MODES[:2] if revision == "base" else MODES:
                    prefix = f"{group}-{cell}"
                    yield {
                        "name": f"{prefix}-{revision}-{mode}",
                        "revision": revision,
                        "mode": mode,
                        "n": n,
                        "planted": planted,
                        "reps": 2 if group == "smoke" else 4,
                        "reference": f"{prefix}-base-default",
                    }
        if group == stage:
            return


def write(path, state):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(state, allow_nan=False, indent=1) + "\n")
    temp.replace(path)


def read(path):
    return json.loads(path.read_text())


def summary(rows):
    def metrics(row):
        values = {k: row[k] for k in ("first_minus_fit", "first_over_fit") if k in row}
        for phase, data in row["phases"].items():
            for key in ("seconds", "redraw", "remaining", "rss_start", "rss_peak"):
                values[f"{phase}_{key}"] = data[key]
        return values

    cold, *warm = map(metrics, rows)
    return {"cold": cold, "warm_median": {k: median(w[k] for w in warm) for k in cold}}


def verify(root, sha):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    require(
        git("rev-parse", "HEAD") == sha and not git("status", "--porcelain"),
        "wrong or dirty checkout",
    )


def worker(job, pins, out):
    final = out / (job["name"] + ".json")
    partial = final.with_suffix(".partial.json")
    state = {"job": job, "pins": pins, "rows": []}
    try:
        ref = job.get("reference", job["name"])
        baseline = (
            None if ref == job["name"] else read(out / (ref + ".json"))["rows"][0]
        )
        measure(job, state, lambda s: write(partial, s), baseline)
        if job["mode"] != "profile":
            state["summary"] = summary(state["rows"])
        write(partial, state)
        partial.replace(final)
    except Exception as error:
        state["error"] = type(error).__name__ + ": " + str(error)
        try:
            write(partial, state)
        except (TypeError, ValueError, OverflowError, RecursionError):
            # A malformed current row must not hide the original failure.
            prior = (
                read(partial)
                if partial.exists()
                else {"job": job, "pins": pins, "rows": []}
            )
            write(partial, {**prior, "error": state["error"]})
        raise


def archive_interruption(final, pins):
    partial = final.with_suffix(".partial.json")
    if partial.exists():
        prior = read(partial)
        same(prior["pins"], pins)
        require("error" not in prior, "stop for diagnosis")
        index = 1
        while (old := final.with_suffix(f".interrupted-{index}.json")).exists():
            index += 1
        partial.replace(old)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--candidate-sha", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--stage", choices=("smoke", "full"), required=True)
    args = parser.parse_args()
    require(sys.version_info[:2] == (3, 13), "use Python 3.13")
    script = Path(__file__).resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    pins = {
        "base": BASE,
        "candidate": args.candidate_sha,
        "driver": sha256(script.read_bytes()).hexdigest(),
    }
    require(args.candidate_sha != BASE, "identical revisions")
    verify(args.base, BASE)
    verify(args.candidate, args.candidate_sha)
    env = None
    for job in schedule(args.stage):
        name = job["name"]
        final = out / (name + ".json")
        if not final.exists():
            require(
                args.stage == "smoke" or name.startswith("full-"), "finish smoke first"
            )
            archive_interruption(final, pins)
            source = getattr(args, job["revision"]).resolve() / "src"
            child_env = dict(
                os.environ,
                **LIMITS,
                PYTHONPATH=str(source),
                MPLBACKEND="Agg",
                PYTHONHASHSEED="0",
                PYTHONDONTWRITEBYTECODE="1",
            )
            print("start", name, flush=True)
            subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--worker",
                    json.dumps([job, pins]),
                    str(out),
                ],
                env=child_env,
                check=True,
            )
        saved = read(final)
        same(saved["job"], job)
        same(saved["pins"], pins)
        env = env or saved["environment"]
        same(saved["environment"], env)
        same(len(saved["rows"]), job["reps"])
        reference = read(out / (job.get("reference", name) + ".json"))
        same(saved["treated"], reference["treated"])
        for i, row in enumerate(saved["rows"]):
            same(row["index"], i)
            check_row(row, reference["rows"][0], job)
        if name != "H2":
            same(saved["summary"], summary(saved["rows"]))
        print("checked", name, flush=True)
    print("PASS", args.stage, flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        worker(*json.loads(sys.argv[2]), Path(sys.argv[3]))
    else:
        main()
