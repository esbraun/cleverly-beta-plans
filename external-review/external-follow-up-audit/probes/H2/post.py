"""One post-fit operation per fresh Linux worker. See H-post-pilot.md."""
import gc
import json
import math
import os
import platform
import signal
import subprocess
import sys
import warnings
from collections import Counter
from functools import wraps
from importlib.metadata import version
from multiprocessing import Pipe
from multiprocessing.connection import Connection
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "H1"))
import ladder as h

CORE = ("assess", "diagnostics", "sensitivity", "refute")
DIAG = ("support", "nuisance_models", "influence", "score_equations", "truncation_curve")
SENS = ("evalue", "elements", "robustness_value", "contour", "marginal_bounds",
        "missingness", "tipping_gamma")
PLOTS = tuple("plot_" + name for name in ("forest", "overlap", "balance", "calibration",
              "influence", "repeats", "sensitivity", "confounding", "curve", "weights"))
ALL = CORE + DIAG + ("balance",) + SENS + ("omitted", "benchmark", "simulate") + PLOTS
REFITS = {"refute": 60, "benchmark": 1, "simulate": 3}
PREP = {"refute": "preview", "plot_sensitivity": "truncation_curve",
        "plot_confounding": "evalue"}
TESTS = ("placebo", "random_common_cause", "subset")
SEED = 402
RECORDS = Path("runs/H-post")
clock = h.clock


def configure(operation, kind, level, n, p):
    h.family = "surv" if operation in ("plot_curve", "plot_weights") else "point"
    h.n, h.p, h.seed, h.level = n, p, SEED, level
    h.cat = dict(iterations=500, depth=6, thread_count=8, allow_writing_files=False,
                 verbose=0, random_seed=SEED)
    return dict(operation=operation, kind=kind, level=level, n=n, p=p, family=h.family,
                encoded=p + (48 if kind == "cat" else 0), pin=h.PIN)


def inputs(cell):
    n, p, op = h.n, h.p, cell["operation"]
    frame, design, target, opts = h.inputs()
    frame.index = 1001 + 3 * h.np.arange(n)
    rng = h.np.random.default_rng(441)
    if cell["kind"] in ("cat", "raw"):
        # Deterministic grouping, independent of A and Y. Every code occurs.
        code = rng.permutation(h.np.arange(n) % 500)
        if cell["kind"] == "cat":
            code //= 10
        frame[f"x{p-1}"] = h.np.array([f"c{i:03}" for i in range(500)])[code]
    if op in ("marginal_bounds", "simulate", "missingness", "tipping_gamma"):
        frame["y"] = rng.binomial(1, 1 / (1 + h.np.exp(.25 - .5 * frame.a - .4 * frame.x1)))
        opts.pop("q_bounds")
        opts["outcome_learner"] = h.models()[0]()
        if op in ("missingness", "tipping_gamma"):
            frame["obs"] = rng.binomial(1, .8, n)
            frame.loc[frame.obs == 0, "y"] = h.np.nan
            design = h.cl.PointTreatment(outcome="y", treatment="a", missingness="obs",
                                         adjustment=tuple(f"x{i}" for i in range(p)))
            opts["missingness_learner"] = h.models()[0]()
    if op == "plot_repeats":
        opts["repeats"] = 2
    return frame, design, target, opts


def operation(op, fit, prepared=None):
    if op == "assess":
        return fit.assess()
    if op == "diagnostics":
        return fit.diagnostics.run_all()
    if op == "sensitivity":
        return fit.sensitivity.run_all()
    if op == "preview":
        return fit.diagnostics.planned_refits()
    if op == "refute":
        return fit.diagnostics.refute()
    if op in DIAG:
        return getattr(fit.diagnostics, op)()
    if op == "balance":
        from cleverly.sensitivity import covariate_balance
        return covariate_balance(fit, random_state=SEED)
    if op in SENS:
        return getattr(fit.sensitivity, op)()
    if op == "omitted":
        return fit.sensitivity.omitted_confounding(cf_y=.05, cf_d=.05)
    if op == "benchmark":
        return fit.sensitivity.benchmark(covariates=("x1",), random_state=SEED)
    if op == "simulate":
        from cleverly.sensitivity import ConfounderStrengthGrid
        grid = ConfounderStrengthGrid(treatment=(0., .05), outcome=(0., .05))
        return fit.sensitivity.simulated_confounding(grid=grid, random_state=SEED)
    if op in PLOTS:
        from cleverly import plotting
        fig = getattr(plotting, op[5:])(prepared if op in PREP else fit)
        fig.canvas.draw()
        return fig
    raise ValueError(op)


def counts(plan, actual):
    return dict(agrees=h.agrees(plan, actual),
                beyond_two=actual > 2 * plan["max"] or actual * 2 < (
                    plan["max"] if plan["exact"] else plan["min"]))


def report_rows(report):
    return [[item.name, str(item.status), item.report is not None] for item in report.items]


def collect(op, obj, row):
    row["returned"] = type(obj).__name__
    if op == "plan":
        row.update(min=int(obj.min_fits), max=int(obj.total_fits), exact=bool(obj.exact))
    elif op == "fit":
        names = tuple(obj.data.covariate_names if h.family == "point" else obj.data.baseline_names)
        row.update(width=len(names), generated=[k for k in names if "__" in k],
                   estimates=len(obj.estimates), first=float(next(iter(obj.estimates.values())).psi))
    elif op == "preview":
        row.update(min=int(obj.min_fits), max=int(obj.total_learner_fits), exact=bool(obj.exact),
                   expected_refits=int(obj.total_refits), seed=obj.random_state,
                   tests=[[t.name, t.draws, t.refits, t.min_fits, t.learner_fits, t.bound]
                          for t in obj.tests])
    elif op == "refute":
        row.update(seed=obj.random_state, tests=[[t.name, len(t.values), len(t.failures),
                   bool(h.np.isfinite(t.values).all())] for t in obj.tests])
    elif op == "simulate":
        row.update(cells=len(obj.cells), failures=sum(t.failure is not None for t in obj.cells))
    elif op == "assess":
        row.update(reports=[report_rows(obj.diagnostics), report_rows(obj.sensitivity)])
    elif op in ("diagnostics", "sensitivity"):
        row.update(reports=[report_rows(obj)])
    elif op in PLOTS:
        row.update(axes=len(obj.axes), drawn=sum(ax.has_data() for ax in obj.axes))
    elif op == "tipping_gamma":
        row["crossing"] = None if obj is None else float(obj)
    elif op in ("contour", "missingness", "truncation_curve", "marginal_bounds", "balance"):
        row["rows"] = len(obj.to_frame())
    elif isinstance(obj, (tuple, list, dict)):
        row["rows"] = len(obj)


def meter_refits():
    from cleverly.estimators.tmle import TMLE
    original = TMLE.refit

    @wraps(original)
    def counted(self, *args, **kwargs):
        start = len(h.calls)
        ok = False
        try:
            result = original(self, *args, **kwargs)
            ok = True
            return result
        finally:
            refits.append((sum(x[3] == "fit" for x in h.calls[start:]), ok))
    TMLE.refit = counted


def measure(pipe, op, i, fn):
    h.calls.clear()
    refits.clear()
    gc.collect()
    row = dict(stage=op, i=i, status="completed")
    ans = None
    with warnings.catch_warnings(record=True) as logged:
        pipe.send((op, i))
        pipe.recv()
        start = clock()
        try:
            ans = fn()
            end = clock()
        except Exception as exc:
            end = clock()
            status = "crashed"
            if isinstance(exc, h.cl.CleverlyError):
                status = "guarded" if type(exc).__name__.endswith("MemoryError") else "refused"
            row.update(status=status, error=type(exc).__name__, message=str(exc)[:600])
        pipe.send("stop")
        pipe.recv()
    wall = end - start
    learner = h.union_seconds((a, b) for a, b, *_ in h.calls)
    fits = Counter((name, r, c) for _, _, name, method, r, c in h.calls if method == "fit")
    largest = max(((r, c) for *_, r, c in h.calls), key=lambda z: math.prod(z), default=(0, 0))
    row.update(wall=wall, learner=learner, overhead=wall - learner, calls=len(h.calls),
               actual=sum(fits.values()), fits=[[*key, value] for key, value in fits.items()],
               largest=largest, refits=len(refits), failed=sum(not ok for _, ok in refits),
               fits_by_refit=[n for n, _ in refits],
               warnings=dict(Counter(w.category.__name__ for w in logged)))
    if row["status"] == "completed":
        try:
            collect(op, ans, row)
        except Exception as exc:
            row.update(status="instrument_error", error=type(exc).__name__, message=str(exc)[:500])
    pipe.send(row)
    pipe.recv()
    return ans, row["status"] == "completed"


def worker(pipe, cell, stage, repeats):
    import cleverly
    import numpy
    h.cl, h.np, h.calls = cleverly, numpy, []
    meter_refits()
    f, d, t, opts = inputs(cell)
    op = cell["operation"]
    if stage == "plan":
        measure(pipe, "plan", 0, lambda: cleverly.CausalStudy(f, design=d).planned_fits(t, **opts))
        return
    for i in range(repeats):
        fit, ok = measure(pipe, "fit", i, lambda: cleverly.CausalStudy(f, design=d).estimate(t, **opts))
        if not ok or cell["kind"] == "raw":
            return
        prepared = None
        if op in PREP:
            prep = PREP[op]
            prepared, ok = measure(pipe, prep, i, lambda: operation(prep, fit))
            if not ok:
                return
        obj, ok = measure(pipe, op, i, lambda: operation(op, fit, prepared))
        if not ok:
            return
        if op in PLOTS:
            from matplotlib import pyplot as plt
            plt.close(obj)
        del obj, fit, prepared


def monitor(child, pipe, started, peak, cell, emit):
    root = h.psutil.Process(child.pid)
    active = None
    rows = []
    while True:
        pending = pipe.poll(h.POLL)
        rss, children = h.rss(root)
        peak = max(peak, rss)
        if active is not None:
            active["peak"] = max(active["peak"], rss)
            active["samples"] += 1
            active["children"] = max(active["children"], children)
        mem = h.psutil.virtual_memory()
        if mem.available < 3 * h.GIB or rss >= mem.total - 3 * h.GIB:
            return "harness_guard", peak, rows, active
        if clock() - started >= h.CAP:
            return "timed_out", peak, rows, active
        if not pending:
            if child.poll() is not None:
                break
            continue
        try:
            msg = pipe.recv()
        except (EOFError, ConnectionResetError):
            break
        if isinstance(msg, tuple):
            active = dict(stage=msg[0], i=msg[1], base=rss, peak=rss, samples=1, children=children)
        elif msg == "stop":
            finished, active = active, None
        else:
            assert (msg["stage"], msg["i"]) == (finished["stage"], finished["i"])
            delta = finished["peak"] - finished["base"]
            unit = 8 * max(h.n * cell["encoded"], math.prod(msg["largest"]))
            row = dict(msg, **finished, delta=delta, design_bytes=unit, design_equiv=delta / unit)
            emit(row)
            rows.append(row)
        pipe.send("ok")
    try:
        rc = child.wait(timeout=max(0, min(10, h.CAP - (clock() - started))))
    except subprocess.TimeoutExpired:
        return "timed_out", peak, rows, active
    status = rows[-1]["status"] if rows and rc == 0 and active is None else "crashed"
    return status, peak, rows, active


def launch(cell, stage, repeats, started, peak, emit):
    parent, child_end = Pipe()
    with parent, child_end:
        fd = child_end.fileno()
        cmd = [sys.executable, "-B", "-u", __file__, stage, str(fd), str(repeats), json.dumps(cell)]
        child = subprocess.Popen(cmd, pass_fds=(fd,), start_new_session=True)
        child_end.close()
        try:
            return monitor(child, parent, started, peak, cell, emit)
        finally:
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                child.wait()


def environment(cell, repeats):
    pkg = ("cleverly", "numpy", "pandas", "scipy", "scikit-learn", "catboost", "psutil")
    mem = h.psutil.virtual_memory()
    return dict(cell, stage="environment", seed=SEED, n_folds=2, n_jobs=1,
                cat=h.cat if h.level == "L1" else None, threads=h.THREADS,
                affinity=len(os.sched_getaffinity(0)), total=mem.total, available=mem.available,
                platform=platform.platform(), os=platform.freedesktop_os_release()["PRETTY_NAME"],
                python=platform.python_version(), versions={k: version(k) for k in pkg},
                matplotlib=version("matplotlib"), cap=h.CAP, poll=h.POLL, repeats=repeats)


def check_env(env):
    pilot = Path("runs/H-ladder-pilot") / f"{env['family']}-{env['level']}-10000-100.jsonl"
    old = json.loads(pilot.read_text().splitlines()[0])
    return (30*h.GIB <= env["total"] <= 33*h.GIB and env["affinity"] == 8
            and env["matplotlib"] == "3.11.2" and all(env[k] == old[k] for k in (
                "seed", "n_folds", "n_jobs", "versions", "affinity", "cat",
                "threads", "python", "os", "pin")))


def paired(fit, result, plan, preview):
    op = result["stage"]
    problems = []
    if not h.agrees(plan, fit["actual"]) or fit["actual"] <= 0 or fit["learner"] <= 0:
        problems.append("fit_count")
    if result["refits"] != REFITS.get(op, 0) or result["failed"]:
        problems.append("refit_count")
    if (len(result["fits_by_refit"]) != result["refits"]
            or result["actual"] != sum(result["fits_by_refit"])
            or (result["refits"] and (min(result["fits_by_refit"]) <= 0 or result["learner"] <= 0))):
        problems.append("learner_count")
    if op == "refute":
        expected = [[test, 20, 0, True] for test in TESTS]
        if (result["tests"] != expected or result["seed"] != SEED or preview["seed"] != SEED
                or preview["expected_refits"] != 60 or not h.agrees(preview, result["actual"])
                or [x[:3] for x in preview["tests"]] != [[test, 20, 20] for test in TESTS]):
            problems.append("refutation")
        for j, (_, _, _, lo, hi, bound) in enumerate(preview["tests"]):
            found = sum(result["fits_by_refit"][20*j:20*j+20])
            if not h.agrees(dict(min=lo, max=hi, exact=bound == "exact"), found):
                problems.append("test_count")
    if op == "simulate" and (result["cells"] != 4 or result["failures"]):
        problems.append("grid")
    if (op in ("assess", "diagnostics", "sensitivity")
            and (len(result.get("reports", [])) != (2 if op == "assess" else 1)
                 or any(not any(item[2] for item in group) for group in result["reports"]))):
        problems.append("empty_report")
    if (result.get("rows", 1) < 1 or result.get("drawn", 1) < 1
            or (result["returned"] == "NoneType" and op != "tipping_gamma")):
        problems.append("empty")
    return problems


def summary(env, rows, peak, elapsed):
    op = env["operation"]
    layout = ["fit"] + ([PREP[op]] if op in PREP else []) + [op]
    reps = env["repeats"]
    plan = rows[0]
    expected = [("plan", 0)] + [(stage, i) for i in range(reps) for stage in layout]
    if [(r["stage"], r["i"]) for r in rows] != expected:
        raise ValueError("incomplete cell")
    bad, ratios, checks = [], [], []
    for row in rows:
        if (row["status"] != "completed" or row["wall"] <= 0 or row["learner"] < 0
                or row["overhead"] < 0 or row["base"] <= 0 or row["peak"] < row["base"]
                or row["peak"] > peak or row["samples"] < 2
                or row["delta"] != row["peak"] - row["base"]
                or row["wall"] - row["learner"] != row["overhead"]):
            bad.append("measurement")
        if row["stage"] in ("plan", "preview") and (row["calls"] or row["refits"]):
            bad.append("plan")
        if row["stage"] != op and row["stage"] != "fit" and row["actual"]:
            bad.append("preparation")
    for i in range(reps):
        block = rows[1+i*len(layout):1+(i+1)*len(layout)]
        fit, result = block[0], block[-1]
        preview = block[1] if op == "refute" else None
        if fit["width"] != env["encoded"] or not fit["estimates"] or not math.isfinite(fit["first"]):
            bad.append("fit_payload")
        want = [f"x{env['p']-1}__c{j:03}" for j in range(1, 50)] if env["kind"] == "cat" else []
        if sorted(fit["generated"]) != want:
            bad.append("encoding")
        bad.extend(paired(fit, result, plan, preview))
        check = dict(fit=counts(plan, fit["actual"]))
        if preview:
            check.update(models=counts(preview, result["actual"]),
                         refits=counts(dict(min=preview["expected_refits"],
                                            max=preview["expected_refits"], exact=True),
                                       result["refits"]))
        checks.append(check)
        ratios.append(result["wall"] / max(1, result["refits"]) / fit["wall"]
                      if fit["wall"] > 0 else None)
    stages = {}
    for stage in layout:
        vals = [r for r in rows if r["stage"] == stage]
        worst = max(vals, key=lambda r: r["peak"])
        keys = ("wall", "learner", "overhead")
        stages[stage] = dict(cold={k: vals[0][k] for k in keys}, peak=worst["peak"],
                             peak_i=worst["i"], design_equiv=worst["design_equiv"],
                             max_delta=max(v["delta"] for v in vals),
                             warm={k: median(v[k] for v in vals[1:]) for k in keys} if reps == 4 else None)
    return dict(stage="summary", status="review" if bad else "completed", problems=sorted(set(bad)),
                stages=stages, elapsed=elapsed, peak=peak, checks=checks, paired_ratios=ratios,
                warm_ratio=median(ratios[1:]) if reps == 4 and None not in ratios else None)


def run(cell, repeats, emit):
    h.controls()
    started = clock()
    env = environment(cell, repeats)
    emit(env)
    if not check_env(env):
        return dict(stage="summary", status="wrong_machine")
    if env["available"] < 3*h.GIB + max(h.GIB, 80*h.n*cell["encoded"]):
        return dict(stage="summary", status="harness_guard")
    peak, rows = 0, []
    raw = cell["kind"] == "raw"
    for stage in (["work"] if raw else ["plan", "work"]):
        status, peak, items, active = launch(cell, stage, repeats, started, peak, emit)
        rows.extend(items)
        if raw:
            good = (status == "refused" and len(rows) == 1 and rows[0]["calls"] == 0 and
                    all(s in rows[0]["message"] for s in ("500", "50 ", f"x{h.p-1}")))
            return dict(stage="summary", status="expected_refusal" if good else "review",
                        observed=status, elapsed=clock()-started, peak=peak, active=active)
        if status != "completed":
            return dict(stage="summary", status=status, during=stage, active=active,
                        elapsed=clock()-started, peak=peak)
        if stage == "plan" and items[0]["calls"]:
            return dict(stage="summary", status="unexpected_learner_in_plan")
    return summary(env, rows, peak, clock()-started)


if __name__ == "__main__":
    stage, fd, repeats, spec = sys.argv[1:]
    cell = json.loads(spec)
    configure(*(cell[key] for key in ("operation", "kind", "level", "n", "p")))
    refits = []
    with Connection(int(fd)) as pipe:
        worker(pipe, cell, stage, int(repeats))
