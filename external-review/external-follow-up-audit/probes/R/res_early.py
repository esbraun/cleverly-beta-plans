"""GCP only. Frozen historical workload selections for X150–162. No study generation."""
import contextlib
import gc
import json
import os
from pathlib import Path
import resource
import sys
import threading
import time
import warnings

# Independent review and coordinator gate between assignments. Units in names are thousands.
groups = {}


def cell(group, name, cap, row, source, **options):
    if name in groups.setdefault(group, {}):
        raise ValueError(name)
    groups[group][name] = (cap, row, source, options)


cell("fixed", "meter", 60, 0, "control")
for p in (100, 300):
    cell("fixed", f"counts{p}", 420, 153, "counts", p=p)
cell("fixed", "widecodes", 120, 154, "wide", codes=True, stop=True)
for name in ("mean", "contrast", "tensor", "sieve"):
    cell("fixed", name, 90, 155, "narrow")
for cf in (False, True):
    suffix = "cf" if cf else "in"
    # p06 captures and keeps selectors. p10 measures their paths without retaining selectors.
    for p in (20, 40):
        cell("large", f"cache{p}{suffix}", 1500, 153, "cache", p=p, cf=cf)
    for strategy in ("ordered", "greedy"):
        cell("search", f"small{strategy}{suffix}", 240, 153, "paths",
             n=5000, p=20, strategy=strategy, cf=cf)
        cell("large", f"path{strategy}{suffix}", 2100, 153, "paths",
             n=20000, p=40, strategy=strategy, cf=cf)
        cell("large", f"r0{strategy}{suffix}", 2400, 153, strategy, cf=cf)
        for k in (10, 30):
            cell("large", f"ct{k}{strategy}{suffix}", 1800, 153, strategy,
                 n=k*1000, cf=cf)
for n in (300, 1000, 3000, 10000):
    cell("large", f"widecodes{n}", 2200, 154, "wide", n=n, codes=True)
for codes in (True, False):
    arm = "codes" if codes else "cat"
    cell("trial", "mid" + arm, 600, 154, "solver", codes=codes, n=600)
    cell("large", "solver" + arm, 2400, 154, "solver", codes=codes)
    for k in (10, 30, 100, 300):
        cell("light" if k == 10 else "large", f"riesz{k}{arm}",
             180 if k == 10 else 1800, 155, "riesz", codes=codes, n=k*1000)
for jobs in (1, 4):
    cell("parallel", f"cat10j{jobs}", 420, 150, "cat", jobs=jobs, n=10000)
    cell("large", f"cat30j{jobs}", 1800, 150, "cat", jobs=jobs, n=30000)
    cell("large", f"cat100j{jobs}", 2400, 150, "cat", jobs=jobs)
for k, p in ((10, 100), (30, 100), (100, 100), (300, 100), (100, 20), (100, 300)):
    for tilts in (2, 3):
        cell("parallel" if k == 10 else "large", f"ipsi{k}p{p}t{tilts}",
             150 if k == 10 else 1800, 157, "ipsi", n=k*1000, p=p, tilts=tilts)
for budget in ("default", "g15", "g30"):
    cell("parallel", budget + "j4small", 135, 157, budget, n=10000)
    cell("large", budget + "j4mid", 1800, 157, budget, n=30000)
    cell("large", budget + "j4", 1800, 157, budget)
cell("large", "g15j1", 1800, 157, "g15", jobs=1)
for route in ("direct", "curve", "msm"):
    for bins in ("", "17"):
        name = route + bins
        source = name if route != "msm" else "msm"
        for explicit in ((True,) if route == "direct" else (False, True)):
            key = name + ("mem" if explicit else "auto")
            args = dict(explicit=explicit, bins=bins)
            cell("dosecheck", key + "gate", 105, 158, source, stop=True, **args)
            if route == "direct" or not explicit:
                cell("dose", key + "small", 270, 158, source, n=3000, **args)
            else:
                cell("large", key + "small", 270, 158, source, n=3000, **args)
            for k in (10, 30, 100):
                cell("large", f"{key}n{k}", 2500, 158, source, n=k*1000, **args)
for basis in ("inter30", "linear70", "inter70"):
    for k in (10, 30, 100):
        cell("projection" if k == 10 else "large", f"{basis}n{k}",
             540 if k == 10 else 2400, 159, basis.replace("linear", "inter"),
             linear=basis == "linear70", n=k*1000)
for keep in (False, True):
    for k in (3, 10, 30, 100):
        cell("rank" if k == 3 else "large", f"rank{k}keep{int(keep)}",
             630 if k == 3 else 2400, 160, "rank", n=k*1000, keep=keep)
for k in (10, 30, 100, 300):
    for src in ("plugin", "ate", "multi", "binary"):
        cell("light" if k == 10 else "large", f"{src}{k}",
             210 if k == 10 else 1800, 161 if src in ("plugin", "ate") else 162,
             src, n=k*1000)


# Each warm assignment is a separate, reviewed timing experiment with its own cold lead-in.
groups["warm"] = {
    name + "warm": (2500, family, src, params)
    for name, (_, family, src, params) in groups["large"].items()
    if src not in {"greedy", "cache", "paths"}
}
groups["projectionwarm"] = {
    name + "warm": (cap, *groups["projection"][name][1:])
    for name, cap in (("inter30n10", 480), ("linear70n10", 240))
}
task, group, arg = sys.argv[1:]
if task == "manifest":
    subset = list(groups[group]) if arg == "all" else arg.split(",")
    if not subset or len(subset) != len(set(subset)) or not set(subset) <= groups[group].keys():
        raise SystemExit(64)
    if group in ("large", "warm") and len(subset) != 1:
        raise SystemExit(64)
    for name, (seconds, row, *_rest) in groups[group].items():
        if name in subset:
            print(name, seconds, row)
    raise SystemExit(0)

archive = Path(arg)
limit, row, source, opts = groups[group][task]
address = 6000000000 if source == "narrow" else (24 if group in ("large", "warm") else 12) * 2**30
resource.setrlimit(resource.RLIMIT_AS, (address, address))
sys.path.insert(0, str(archive))
import numpy as np
import psutil
from harness import data, learners, routes

# Each case gets its own directory, also inherited by loky subprocesses.
logs = archive / ("logs-" + task)
logs.mkdir()
os.environ[learners.LOG_ENV] = str(logs)
proc = psutil.Process()
lock = threading.Lock()
done = threading.Event()
peaks = {}
phase = "start"
paths = []
dictionaries = []
solves = []
attempts = 0
sampling_errors = []


def log(stage, **values):
    print(json.dumps(dict(task=task, stage=stage, **values), default=str), flush=True)


def sample():
    with lock:
        rss = pss = threads = children = max_vms = 0
        for p in [proc, *proc.children(recursive=True)]:
            try:
                info = p.memory_info()
                rss += info.rss
                max_vms = max(max_vms, info.vms)
                threads += p.num_threads()
                children += p.pid != proc.pid
                with open(f"/proc/{p.pid}/smaps_rollup") as f:
                    pss += 1024 * next(int(v.split()[1]) for v in f if v.startswith("Pss:"))
            except (psutil.NoSuchProcess, FileNotFoundError, ProcessLookupError, StopIteration):
                continue
            except OSError:
                if p.is_running():
                    raise
        values = dict(rss=rss, pss=pss, max_process_vms=max_vms, children=children, threads=threads,
                      shm=psutil.disk_usage("/dev/shm").used, available=psutil.virtual_memory().available)
        for key in (phase, "whole"):
            record = peaks.setdefault(key, values.copy())
            for name, value in values.items():
                record[name] = (min if name == "available" else max)(record[name], value)
        return values


def monitor():
    try:
        while not done.wait(0.05):
            sample()
    except Exception as exc:
        sampling_errors.append(repr(exc))


@contextlib.contextmanager
def stage(name):
    global phase
    phase = name
    before = sample()
    log("enter", phase=name, before=before)
    started = time.perf_counter()
    try:
        yield
    finally:
        wall = time.perf_counter() - started
        after = sample()
        log("exit", phase=name, elapsed=wall, peak=peaks[name], after=after)


def control():
    # The same tree sampler and learner log used in the historical route cases.
    rng = np.random.default_rng(0)
    learner = learners.learner_set("L0")["regression"]
    x, y = rng.normal(size=(60, 5)), rng.normal(size=60)
    learner.fit(x, y)
    before = sample()
    counted = learners.summarize_calls(learners.read_logs(str(logs)))["fit_calls"]
    with stage("retention"):
        copies = [np.full((2048, 1024), j + 1.0) for j in range(10)]
        learner.fit(x, y)
        time.sleep(0.3)
    injected = learners.summarize_calls(learners.read_logs(str(logs)))["fit_calls"]
    ratios = {key: (peaks["retention"][key] - before[key]) / copies[0].nbytes
              for key in ("rss", "pss")}
    log("control", expected="one then two fits and >8 copies each", observed=[counted, injected],
        ratios=ratios)
    if (counted, injected) != (1, 2) or min(ratios.values()) <= 8:
        raise RuntimeError("measurement control missed")


def read(name):
    return (archive / name).read_text(encoding="utf-8")


def patch(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(old)
    return text.replace(old, new)


def observed_path():
    import cleverly.estimators.ctmle as ct

    build = ct._Selector.build_path
    get = ct._Selector.propensity
    maximum = 0
    misses = 0

    def fetch(self, covariates, train, tag):
        nonlocal maximum, misses
        if (tag, covariates) not in self._cache:
            misses += 1
        result = get(self, covariates, train, tag)
        maximum = max(maximum, len(self._cache))
        if source == "greedy" and misses in (356, 711):
            log("prefix", tag=tag, misses=misses, entries=len(self._cache), maximum=maximum,
                bytes=sum(v.nbytes for v in self._cache.values()))
            if misses == 711:
                raise Prefix()
        return result

    def capture(self, train, tag):
        path = build(self, train, tag)
        # Cache and path share propensity arrays. Count the underlying storage once.
        storage = {}
        seen = set()

        def visit(obj):
            if id(obj) in seen or isinstance(obj, (int, str, bytes, float, type, type(None))):
                return
            seen.add(id(obj))
            if isinstance(obj, np.ndarray):
                while isinstance(obj.base, np.ndarray):
                    obj = obj.base
                storage[id(obj)] = obj.nbytes
            elif isinstance(obj, dict):
                for value in obj.values():
                    visit(value)
            elif isinstance(obj, (tuple, list, set)):
                for value in obj:
                    visit(value)
            else:
                if hasattr(obj, "__dict__"):
                    visit(vars(obj))
                for slot in getattr(type(obj), "__slots__", ()):
                    visit(getattr(obj, slot, None))

        visit(path)
        path_bytes = sum(storage.values())
        visit(self._cache)
        entry = dict(tag=tag, positions=len(path), entries=len(self._cache), path_bytes=path_bytes,
                     cache_bytes=sum(v.nbytes for v in self._cache.values()),
                     union_bytes=sum(storage.values()), maximum=maximum,
                     targeted=sum(c.targeted is not None for c in path),
                     submodel=sum(c.submodel is not None for c in path))
        paths.append(entry)
        log("path", **entry)
        return path

    ct._Selector.build_path = capture
    ct._Selector.propensity = fetch


def archived():
    ns = {"__name__": "historical"}
    if source == "counts":
        text = patch(read(source), "for p in (100, 300):", f"for p in ({opts['p']},):")
        for line in ('sys.path.insert(0, ".")', 'sys.path.insert(0, "../../rows/X153/probes/scale")'):
            text = patch(text, line, "")
        text = patch(text, "plan = build(ctx).plan()",
                     "plan = build(ctx).plan(); observe(opts, plan)")
        records = []
        def observe(options, plan):
            records.append(plan.total_fits)
            log("grid", options=options, fits=plan.total_fits, searches=plan.searches,
                exact=plan.exact, notes=plan.notes)
        ns["observe"] = observe
    elif source == "narrow":
        if task in ("mean", "contrast"):
            sys.argv = ["regime", "regime_" + task]
            text = patch(read("regime"), "study = cleverly.CausalStudy(",
                         'truth.design.update(baseline=["x001"], time_varying=[[], [], []])\nstudy = cleverly.CausalStudy(')
        else:
            sys.argv = ["tensor", task]
            text = patch(read("tensor"), "n, d = 600, 8", "n, d = 600, 2")
        text = patch(text, 'for step in ("planned_fits", "estimate"):',
                     'success = []\nfor step in ("planned_fits", "estimate"):')
        text = patch(text, '        print(step, "ok"', '        success.append(step)\n        print(step, "ok"')
    else:
        observed_path()
        text = read(source)
        if source == "cache":
            text = patch(text, "((5000, 20), (20000, 20), (20000, 40))",
                         f"((20000, {opts['p']}),)")
            text = patch(text, "enabled=False", f"enabled={opts['cf']}")
        else:
            text = patch(text, "n, p = 20000, 40", f"n, p = {opts['n']}, {opts['p']}")
            text = patch(text, '("ordered", "greedy")', repr((opts["strategy"],)))
            text = patch(text, "(False, True)", repr((opts["cf"],)))
    with stage(source):
        exec(compile(text, f"archive/{source}", "exec"), ns)
    if source == "counts" and len(records) != 9:
        raise RuntimeError("incomplete planning grid")
    if source == "narrow" and len(ns["success"]) != 2:
        raise RuntimeError("admission control did not complete both calls")
    if source in ("cache", "paths"):
        log("estimate", psi=ns["r"]["ate"].psi, mechanisms=ns["r"].ctmle_selection.mechanism_fits)
        if not paths:
            raise RuntimeError("path hook was not reached")


class Prefix(BaseException):
    pass


class Entry(BaseException):
    pass

def configure():
    if source in ("riesz", "binary", "multi"):
        spec = dict(data=dict(family="point", p=100, outcome="binary"),
                    route_options=dict(dictionary="linear", representer="direct"))
        if row == 162:
            spec = dict(data=dict(family="mediation", p=100, mediator=source),
                        route_options=dict(functional="natural"))
    else:
        spec = json.loads(read("default" if source == "ipsi" else source))
    config = spec["data"]
    options = spec.setdefault("route_options", {})
    for key in ("n", "p"):
        if key in opts:
            config[key] = opts[key]
    if opts.get("codes"):
        config["categorical"] = "codes"
    if "jobs" in opts:
        spec["n_jobs"] = opts["jobs"]
    builder = {
        150: "point_tmle", 153: "x153_route.py:build", 154: "trial.py:atmle",
        155: "riesz.py:riesz", 157: "ipsi.py:build", 159: "projection.py:build",
        160: "ranking.py:rank", 161: "point_tmle" if source == "ate" else "learned.py:build",
        162: "mediation.py:build",
    }.get(row)
    if row == 153:
        options["cross_fit"] = opts["cf"]
    if source == "ipsi":
        spec["n_jobs"] = 1
        options["tilts"] = opts["tilts"]
    if row == 158:
        builder = "dose.py:" + spec["route"].split(":")[-1]
        if opts["bins"]:
            options["density_bins"] = 17
        if not opts["explicit"]:
            spec.pop("max_memory_bytes")
    if row == 159 and opts["linear"]:
        options["basis"] = "linear"
    if row == 160:
        options["keep_fits"] = opts["keep"]
    return spec, builder


def diagnostic_hooks():
    if row == 153:
        observed_path()
    if row == 154:
        import cleverly.estimators.atmle as atmle
        path = atmle._RLoss.path
        def timed(self, grid):
            start = time.perf_counter()
            try:
                return path(self, grid)
            finally:
                solves.append((len(grid), time.perf_counter() - start))
        atmle._RLoss.path = timed
    if row == 155:
        import cleverly.riesz.direct as direct
        fit = direct.fit_dictionary
        def measured(*args, **kwargs):
            d = fit(*args, **kwargs)
            dictionaries.append((phase, d.n_columns, d.levels.shape, d.levels.nbytes,
                                 sum(v.nbytes for v in d.column_values)))
            return d
        direct.fit_dictionary = measured
    if row == 159:
        # Preserve the original report calls. Time each public operation separately.
        text = read("projection.py")
        for expr, name in (("result.heterogeneity_test()", "test"),
                           ("result.effect_curve(grid=grid, random_state=0)", "curve"),
                           ("curve.predict(grid, interval=True)", "interval")):
            text = patch(text, expr, f'timed("{name}", lambda: {expr})')
        def timed(name, fn):
            before = time.perf_counter()
            answer = fn()
            log("part", name=name, elapsed=time.perf_counter()-before, memory=sample())
            return answer
        ns = {"__name__": "projection", "timed": timed}
        exec(compile(text, "archive/projection.py", "exec"), ns)
        return ns["build"]


def projection_payload(result, width, label):
    model = result.nuisance.effect_modification
    curves = [e.influence_curve for e in result.estimates.values()]
    arrays = [model.design, *curves]
    if (model.design.shape != (10000, width) or len(curves) != width
            or any(a.shape != (10000,) for a in curves)
            or any(a.dtype != np.float64 or not (a.flags.c_contiguous or a.flags.f_contiguous)
                   for a in arrays)):
        raise RuntimeError("unexpected projection storage")
    spans = sorted((a.ctypes.data, a.ctypes.data + a.nbytes) for a in arrays)
    disjoint = all(b <= c for (_, b), (c, _) in zip(spans, spans[1:]))
    separate = not any(np.shares_memory(a, result.data.covariates) for a in arrays)
    log("payload", label=label, terms=model.n_terms, estimates=len(curves),
        basis=model.design.nbytes, influences=sum(a.nbytes for a in curves),
        disjoint=disjoint, separate_from_covariates=separate)
    if not disjoint or not separate:
        raise RuntimeError("cannot add overlapping payloads")
    return {name: e.psi for name, e in result.estimates.items()}


def projection_scans(result, test):
    # Separate mechanistic check, after all native timings. No changes to the fit.
    model = result.nuisance.effect_modification
    cls = type(model)
    original = cls.intercept_columns
    for reuse in (False, True):
        reads = scans = 0
        saved = None

        def observed(self):
            nonlocal reads, scans, saved
            if self is not model:
                return original.fget(self)
            reads += 1
            if not reuse or saved is None:
                scans += 1
                saved = original.fget(self)
            return saved

        try:
            cls.intercept_columns = property(observed)
            with stage("single_scan" if reuse else "count_scans"):
                answer = result.heterogeneity_test()
        finally:
            cls.intercept_columns = original
        log("scans", reuse=reuse, reads=reads, scans=scans, intercepts=saved,
            named=model.terms.count("(intercept)"), identical=answer == test)


def projection_budgets(ctx, width, expected):
    # The archived route does not forward the memory budget. Change only these
    # extra control calls, keeping the original warm workload entirely intact.
    from cleverly.estimators import _memory
    text = patch(read("projection.py"), "outcome_by_arm=True,",
                 "outcome_by_arm=True, max_memory_bytes=budget,")
    for budget in (37735199, 37735200):
        ns = {"__name__": "budget_control", "budget": budget}
        exec(compile(text, "archive/projection.py", "exec"), ns)
        before = attempts
        previous = len(learners.read_logs(str(logs)))
        with stage(f"budget_build{budget}"):
            workload = ns["build"](ctx)
            plan = workload.plan()
        log("budget_plan", budget=budget, fits=plan.total_fits, exact=plan.exact,
            notes=plan.notes, attempts=attempts-before)
        try:
            with stage(f"budget_fit{budget}"):
                result = workload.fit()
        except _memory.PointMemoryError as exc:
            log("budget_refusal", budget=exc.budget, predicted=exc.predicted, message=str(exc))
        else:
            actual = projection_payload(result, width, budget)
            log("budget_return", budget=budget, identical=actual == expected)
            del result
        log("budget_calls", budget=budget, attempts=attempts-before,
            **learners.summarize_calls(learners.read_logs(str(logs))[previous:]))


def route():
    spec, builder = configure()
    config = spec["data"]
    opts_route = spec["route_options"]
    jobs = spec.get("n_jobs", 1)
    log("settings", builder=builder, data=config, options=opts_route, jobs=jobs,
        budget=spec.get("max_memory_bytes"), learner=spec.get("learner", "L0"),
        expected="early guard or stop at first learner" if opts.get("stop") else
                 "711 uncached propensities only" if source == "greedy" else
                 "completed reports or named guard, compare counts and tree peaks")
    with stage("data"):
        frame, truth = data.make(**config, seed=0, n_truth=1000)
        design = data.design_bytes(frame, truth)
    log("input", frame_bytes=int(frame.memory_usage(deep=True).sum()), design=design)
    with stage("build"):
        custom = diagnostic_hooks()
        make = custom or routes.resolve(builder, base_dir=str(archive))
        ctx = routes.Context(frame, truth, learners.learner_set(spec.get("learner", "L0"),
                             seed=0, catboost_threads=1), options=opts_route,
                             random_state=0, n_jobs=jobs, max_memory_bytes=spec.get("max_memory_bytes"))
        workload = make(ctx)
    design = workload.design_bytes or design
    width = design // (8 * len(frame))
    if row == 160:
        width += opts_route["m"] - data.CovariateLayout(100).n_binary - 1
    if row == 159:
        k = opts_route["k"]
        width = 1 + k + (0 if opts["linear"] else k*(k-1)//2)
    if group == "projectionwarm":
        log("projection_expected", law=truth.law, terms=width, df=width-1,
            fits_each=30, post_calls=0, test_slower_than_fit=not opts["linear"],
            predicted=37735200, retained_bytes=16*width*len(frame),
            intercept_scans=[width+1, 1], identical=True)
    log("denominator", historical=design, comparison=8 * width * len(frame))
    original = learners._InstrumentedBase._fit
    def first(self, *args, **kw):
        global attempts
        attempts += 1
        if attempts == 1:
            log("first", phase=phase, memory=sample())
        if phase == "plan":
            raise RuntimeError("learner on planning path")
        if opts.get("stop"):
            raise Entry()
        return original(self, *args, **kw)

    if jobs == 1:
        learners._InstrumentedBase._fit = first
    if spec.get("plan", True):
        with stage("plan"):
            plan = workload.plan()
        log("plan", fits=plan.total_fits, exact=plan.exact, notes=plan.notes,
            searches=plan.searches, peak_bytes=plan.peak_bytes)
    if learners.read_logs(str(logs)):
        raise RuntimeError("unexpected learner call before fit")
    for index in range(4 if group in ("warm", "projectionwarm") else 1):
        with stage(f"fit{index}"):
            start = time.time()
            result = workload.fit()
            end = time.time()
        if opts.get("stop") or source == "greedy":
            raise RuntimeError("missed stop")
        calls = learners.read_logs(str(logs))
        summary = learners.summarize_calls(calls, start, end)
        window = [v for v in calls if start <= v["t0"] <= end]
        log("fit", index=index, workers=len({v["pid"] for v in window}), wall=end-start,
            largest_learner_matrix=max((8*v["rows"]*v["cols"] for v in window), default=0),
            widest_learner_input=max((v["cols"] for v in window), default=0),
            held=sample(), **summary)
        if not summary["fit_calls"]:
            raise RuntimeError("missing fit log")
        with stage(f"report{index}"):
            report = workload.report(result)
        log("report", index=index, rows=len(report), text=str(report)[:3000],
            estimates=report.to_dict("records") if row in (150, 157) else None)
        if group == "projectionwarm":
            test = report[1]
            log("wald", index=index, statistic=test.statistic, df=test.df, p_value=test.p_value,
                post_calls=len(learners.read_logs(str(logs)))-len(calls), attempts=attempts)
            if index == 3:
                expected = projection_payload(result, width, "native")
                projection_scans(result, test)
                log("scans_end", calls=learners.summarize_calls(learners.read_logs(str(logs))))
        if row == 160:
            log("rank", count=len(result.kept_fits),
                entries=[(r.candidate, r.estimate.psi, r.adjusted_pvalue) for r in result.entries])
        if row == 155 and not dictionaries:
            raise RuntimeError("dictionary hook not reached")
        if row == 154 and not solves:
            raise RuntimeError("lasso hook not reached")
        del result, report, calls, window
        learners.CALLS.clear()
        gc.collect()
    if group == "projectionwarm" and not opts["linear"]:
        projection_budgets(ctx, width, expected)


if __name__ == "__main__":
    import cleverly
    watcher = threading.Thread(target=monitor, daemon=True)
    watcher.start()
    status = "completed"
    log("start", row=row, group=group, inputs=opts, source=source, cap=limit,
        address_limit=address, provenance=read("sources").splitlines())
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("always")
            messages = {}
            def warning(message, category, filename, lineno, *args, **kw):
                key = (phase, category.__name__, str(message))
                if key not in messages:
                    log("warning", phase=phase, category=category.__name__, text=str(message))
                messages[key] = messages.get(key, 0) + 1
            warnings.showwarning = warning
            if source == "control":
                control()
            elif source in ("counts", "cache", "paths", "narrow"):
                archived()
            else:
                route()
    except Entry:
        if phase != "fit0" or attempts != 1 or learners.read_logs(str(logs)):
            raise RuntimeError("unexpected stop phase or downstream fit")
        status = "entry"
    except Prefix:
        status = "prefix"
    except cleverly.CleverlyError as exc:
        log("exception", phase=phase, kind=type(exc).__name__, message=str(exc))
        if phase not in ("plan", "fit0") or attempts or learners.read_logs(str(logs)):
            raise
        if row not in (157, 158) and not opts.get("stop"):
            raise
        status = "inspect_refusal"
    finally:
        done.set()
        watcher.join()
        log("resources", metrics=peaks, max_self_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            parent_attempts=attempts, warnings=sum(messages.values()), dictionaries=dictionaries,
            path_counts=[n for n, seconds in solves], solver_seconds=sum(t for n, t in solves),
            calls=learners.summarize_calls(learners.read_logs(str(logs))))
    if sampling_errors or not peaks.get("whole", {}).get("pss"):
        raise RuntimeError(f"sampler missing or failed {sampling_errors}")
    log("finished", status=status)
