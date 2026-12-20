"""Historical R cost witnesses only. Invoke via res_late.sh on GCP."""
import collections
from functools import wraps
import importlib
import json
from pathlib import Path
import random
import resource
import sys
import threading
import time
import warnings

task, directory = sys.argv[1:]
archive = Path(directory)
limit = 12 * 2**30
resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
sys.path.insert(0, str(archive))
import numpy as np
import psutil
from harness import data, learners
from harness.routes import Context

random.seed(0)
np.random.seed(0)
now = time.perf_counter
start = now()
process = psutil.Process()
lock = threading.Lock()
done = threading.Event()
sampler_errors = []
counts = collections.Counter()
seconds = collections.Counter()
phase = "setup"


def log(event, **fields):
    print(json.dumps(dict(task=task, event=event, elapsed=now() - start, **fields),
                     default=str), flush=True)


def rss():
    total = process.memory_info().rss
    for child in process.children(recursive=True):
        try:
            total += child.memory_info().rss
        except psutil.NoSuchProcess:
            pass
    return total


peak = absolute = rss()


def sample():
    global peak, absolute
    try:
        while not done.wait(.05):
            with lock:
                value = rss()
                peak = max(peak, value)
                absolute = max(absolute, value)
    except Exception as error:
        sampler_errors.append(repr(error))


def measure(label, fn):
    global phase, peak, absolute
    phase = label
    with lock:
        peak = baseline = rss()
    before = len(learners.CALLS)
    old, elapsed = counts.copy(), seconds.copy()
    log("enter", phase=phase, rss=baseline)
    begin = now()
    try:
        return fn()
    finally:
        wall = now() - begin
        with lock:
            local_peak = max(peak, rss())
            absolute = max(absolute, local_peak)
        calls = learners.CALLS[before:]
        log("leave", phase=phase, wall=wall, rss_peak=local_peak, delta=local_peak - baseline,
            counts=counts - old, seconds=seconds - elapsed, **learners.summarize_calls(calls))
        phase = "between"


def watch(obj, name, label=None, detail=None):
    original = getattr(obj, name)
    key = label or name

    @wraps(original)
    def wrapped(*args, **kw):
        counts[key] += 1
        i = len(learners.CALLS)
        begin = now()
        try:
            value = original(*args, **kw)
        finally:
            seconds[key] += now() - begin
        if detail:
            detail(value, args, kw, i)
        return value

    setattr(obj, name, wrapped)


def hook(module, *names):
    target = importlib.import_module("cleverly." + module)
    for name in names:
        watch(target, name)
    return target


def read(name):
    return (archive / name).read_text(encoding="utf-8")


def adapt(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"unexpected archive fragment {old!r}")
    return text.replace(old, new)


def run(name, args=(), changes=()):
    file = str(archive / (name + ".py"))
    source = read(name + ".py")
    for old, new in changes:
        source = adapt(source, old, new)
    sys.argv = [file, *map(str, args)]
    namespace = dict(__name__="__main__", __file__=file, measure=measure, late_measure=measure, log=log)
    log("archive", name=name, args=args, edits=[a for a, _ in changes])
    exec(compile(source, file, "exec"), namespace)
    return namespace


def control():
    # Count three injected learner fits and detect two retained 32 MiB arrays.
    def planted():
        x = np.arange(40, dtype=float).reshape(20, 2)
        for _ in range(3):
            learners.learner_set("L0")["regression"].fit(x, x[:, 0])
        held = [np.ones((4096, 1024)) for _ in range(2)]
        time.sleep(.3)
        return held

    baseline = rss()
    held = measure("injected", planted)
    fits = learners.summarize_calls(learners.CALLS)["fit_calls"]
    if fits != 3 or peak - baseline < 56 * 2**20 or len(held) != 2:
        raise RuntimeError("measurement control insensitive")


class StopAtEntry(BaseException):
    pass


def check_rows(report):
    for item in report.checks:
        log("check", name=item.name, status=item.status, refits=item.refits,
            reading=item.reading[:1800], detail=str(item.detail)[:1500])


def density():
    mod = hook("validation._density_checks", "projection")
    watch(mod, "coverage_basis", detail=lambda out, a, k, i:
          log("basis", phase=phase, rows=len(a[0]), columns=out.columns, form=out.form))


def separation():
    hook("sensitivity.simulated_confounding", "_classes_separate", "_binary_model", "_calibrate")


def raw_l0():
    # p02 and p03 used the bare L0 classes, not harness.instrument.
    for cls, predict in ((learners.L0Classifier, "predict_proba"), (learners.L0Regressor, "predict")):
        watch(cls, "fit", cls.__name__ + ".fit")
        watch(cls, predict, cls.__name__ + "." + predict)


def route(name):
    spec = json.loads(read(name + ".json"))
    cfg = spec["data"]
    changes = []
    if name == "reassign":
        if task == "codes":
            cfg.update(categorical="codes")
        if task == "small":
            cfg.update(n=1000, p=10)
        mod = hook("validation._reassignment")
        select = mod.select_propensity

        def inspect(x, arm, members, yours, **kw):
            n, k = x.shape
            names = [key for key, _ in members]
            rows = n - n // kw["folds"]
            bound = max(4 * x.nbytes, 2**30)
            pair_bytes = rows * (k * (k + 1) // 2) * 12
            spline_bytes = rows * 7 * k * 16
            log("selection", n=n, k=k, folds=kw["folds"], members=names, bound=bound,
                pair_bytes=pair_bytes, spline_bytes=spline_bytes, design=x.nbytes,
                expected_pair=pair_bytes <= bound, expected_spline=spline_bytes <= bound)
            if task != "small":
                raise StopAtEntry
            return select(x, arm, members, yours, **kw)

        mod.select_propensity = inspect
    elif name == "benchmark":
        cfg.update(n=10000)
        separation()
        if task == "anchor":
            changes.append(("benchmark_covariates=names,", ""))
    else:
        cfg.update(n=5000)
        if task == "three":
            cfg.update(nodes=3)
        density()
    log("spec", data=cfg, options=spec["route_options"], seed=0, learner="L0", jobs=1)
    frame, truth = measure("frame", lambda: data.make(**cfg, seed=0))
    ctx = Context(frame, truth, learners.learner_set("L0"), spec["route_options"])
    build = run(name, changes=changes)["build"]
    work = measure("build", lambda: build(ctx))
    log("baseline", frame_bytes=int(frame.memory_usage(deep=True).sum()), design=work.design_bytes)
    if work.plan:
        plan = measure("plan", work.plan)
        log("plan", text=plan.text, total=plan.total_fits)
    try:
        result = measure("operation", work.fit)
    except StopAtEntry:
        log("stop", where="select_propensity")
        return
    if task in ("reassign", "codes"):
        raise RuntimeError("did not reach selection")
    if name == "five":
        check_rows(result)
    report = measure("report", lambda: work.report(result))
    log("result", type=type(result).__name__, rows=None if report is None else len(report))


def dr():
    mod = hook("sensitivity.evalue")
    watch(mod, "_evalue_from_selection", detail=lambda out, a, k, i:
          log("evalue", phase=phase, **learners.summarize_calls(learners.CALLS[i:])))
    edits = [("rep = res.assess()", 'rep = measure("assess", res.assess)')]
    if task != "dr":
        # Only the sensitivity portion of the battery. An unrestricted diagnostics
        # battery would introduce independent default-library and drift replays.
        flag = task == "drplus"
        edits = [('rep = res.assess()', f'rep = measure("sensitivity", lambda: res.sensitivity.run_all(include_refits={flag}, random_state=0))'),
                 ("assess() with no flags made", f"sensitivity.run_all(include_refits={flag}) made"),
                 ('print("assess header:", str(rep.summary()).splitlines()[2:4])', ''),
                 ('r2 = compositions.fit(base, learners.learner_set("L0"), n=1500)', ''),
                 ('b = len(fits()); r2.sensitivity.evalue(); print("TMLE fit: E-value made", len(fits()) - b, "fit calls")', '')]
    env = run("dr", changes=edits)
    if task != "dr":
        log("items", statuses=[(x.name, x.status, x.detail) for x in env["rep"].items])
    log("cache", entries=[(e.operation, e.evictable) for e in env["res"].assessment_cache.info()
                          if "evalue" in e.operation])


def point():
    density()
    edits = [('r.diagnostics.learners(checks=(call,), random_state=0)',
              'report = measure("history", lambda: r.diagnostics.learners(checks=(call,), random_state=0'
              + (', plan_only=True' if task == "pointplan" else '') + '))')]
    check_rows(run("point", (100000, 100, "history"), edits)["report"])


def swap():
    mod = hook("validation._learner_assessment")
    refit = mod._refit
    original_show = warnings.showwarning

    def show(message, category, *args, **kw):
        if category.__name__ == "CostWarning":
            log("warning", phase=phase, text=str(message))
        return original_show(message, category, *args, **kw)

    warnings.showwarning = show

    def count(*args, **kw):
        log("refit", phase=phase, index=kw["replicate"])
        if phase == "swaps" and task == "swapentry":
            raise StopAtEntry
        result = refit(*args, **kw)
        counts["failures" if type(result).__name__ == "ReplicationFailure" else "returned"] += 1
        return result

    mod._refit = count
    extra = ""
    if task == "swapglm":
        # Match the pin's parametric classifier swap. Policy-step indicators
        # can separate the stacked labels with an unpenalized classifier.
        extra = ', alternatives={"glm": {"outcome": GLM(), "treatment": LogisticRegression(max_iter=1000)}}'
    edits = [('warnings.simplefilter("ignore")', 'warnings.simplefilter("default")'),
             ('import _law as L', 'import _law as L\nfrom cleverly.learners import GLM'),
             ('r.diagnostics.learners(plan_only=True)', 'r.diagnostics.learners(plan_only=True' + extra + ')'),
             ('print(f"plan {c.name}: refits={c.refits} {c.reading[:120]}")',
              'log("preview", name=c.name, refits=c.refits, text=c.reading, detail=c.detail)'),
             ('r.diagnostics.learners(checks=(check,), random_state=0)',
              'measure(check, lambda: r.diagnostics.learners(checks=(check,), random_state=0' + extra + '))')]
    try:
        run("swap", (500,), edits)
    except StopAtEntry:
        log("stop", where="first swap refit")
        return
    if task == "swapentry":
        raise RuntimeError("no swap entry")


def sensitivity():
    mod = hook("sensitivity.marginal")
    watch(mod._LinearQuantile, "fit", "linear_quantile", detail=lambda out, a, k, i:
          log("solver", shape=a[1].shape, chosen=out.solver_))
    from sklearn.linear_model import QuantileRegressor
    watch(QuantileRegressor, "fit", "primal_quantile")
    hook("sensitivity.missingness", "_targeted_tilt")
    if task.startswith("lp"):
        run("lp", ("2000x" + task[2:],))
        return
    raw_l0()
    edits = [('out = fn()', 'out = measure(name, fn)'),
             ('from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting',
              'from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting, Runtime'),
             ('TMLEMethod(models=models,', 'TMLEMethod(runtime=Runtime(random_state=0), models=models,')]
    if task == "complete":
        edits.append(("missing_outcome=missing", "missing_outcome=False"))
    args = (3000, 100, "continuous", "L0", "marginal_g2") if task == "gamma" else (
        10000, 100, "binary", "L0", "missingness", "tipping")
    run("sensitivity", args, edits)


def redraw():
    mod = hook("sensitivity._balance_bands")
    watch(mod, "_smd_null_draws", detail=lambda out, a, k, i:
          log("draws", rows=a[0].n, arms=a[0].arms, draws=a[1],
              seconds_priced=mod.draw_price(a[0]) * a[1] / 1e12))
    watch(mod, "default_draws", detail=lambda out, a, k, i:
          log("default", family=a[1], chosen=out, uncapped=mod.forced_seconds(*a)))
    if task == "redraw":
        run("redraw", (1,), [("100_000, 11", "10_000, 11"), ("range(3)", "range(1)")])
    else:
        changes = [] if task == "arms" else [("((3,2),(5,2))", "((5,2),)")]
        changes.append(('print(f"K={K}', 'print(f"reference={b.reference} seconds={dt} K={K}'))
        run("arms", changes=changes)


def main():
    log("start", ceiling=limit)
    if task == "control":
        control()
    elif task in ("dr", "drminus", "drplus"):
        dr()
    elif task in ("swapglm", "swapentry"):
        swap()
    elif task in ("pointplan", "point"):
        point()
    elif task in ("lp100", "lp355", "gamma", "tilt", "complete"):
        sensitivity()
    elif task in ("redraw", "arms", "matched"):
        redraw()
    elif task == "separate":
        separation()
        run("separate", (20000, 100), [
            ("sep = _classes_separate(Z, cd.treatment)",
             'sep = measure("separation", lambda: _classes_separate(Z, cd.treatment))'),
            ("s, m = _binary_calibration(Z, cd.treatment, [0], np.full(n, 1.0 / n))",
             's, m = measure("calibration", lambda: _binary_calibration(Z, cd.treatment, [0], np.full(n, 1.0 / n)))')])
    elif task in ("benchmark", "anchor"):
        route("benchmark")
    elif task in ("reassign", "codes", "small"):
        route("reassign")
    elif task in ("five", "three"):
        route("five")
    elif task == "trace":
        run("trace", (10000,))
    elif task in ("long", "split"):
        raw_l0()
        run("plot", ("long" if task == "long" else "long_balance_split", 10000, 100),
            [('fig = fn()', 'fig = late_measure(tag, fn)'), ('r = fn()', 'r = late_measure("fit", fn)')])
    else:
        raise ValueError(task)


thread = threading.Thread(target=sample, daemon=True)
thread.start()
try:
    main()
finally:
    done.set()
    thread.join()
    log("metrics", rss=max(absolute, rss()), counts=counts, seconds=seconds,
        **learners.summarize_calls(learners.CALLS))
if sampler_errors:
    raise RuntimeError(sampler_errors)
log("end")
