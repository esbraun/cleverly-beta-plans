"""One GCP-only historical scale witness. The source and blob checks are in scale.sh."""
import json
import resource
import sys
import threading
import time
import warnings
from pathlib import Path

task, directory, cap = sys.argv[1:]
resource.setrlimit(resource.RLIMIT_AS, (int(cap), int(cap)))
sys.path.insert(0, str(Path("../library-audit-2026-12-06").resolve()))
import psutil


def log(stage, **values):
    print(json.dumps(dict(case=task, stage=stage, **values), default=str), flush=True)


def source(name):
    return (Path(directory) / name).read_text(encoding="utf-8")


def execute(name, text=None):
    env = {"__name__": f"archived_{name}"}
    exec(compile(source(name) if text is None else text, f"archive/{name}", "exec"), env)
    return env


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"unexpected source at {old!r}")
    return text.replace(old, new)


def cache():
    import cleverly.estimators.ctmle as ct

    class Retain(dict):
        def pop(self, key, default=None):
            return self.get(key, default)

    init = ct._Selector.__init__
    build = ct._Selector.build_path

    def start(self, *args, **kw):
        init(self, *args, **kw)
        if task == "mutant":
            self._cache = Retain(self._cache)

    def inspect_path(self, train, tag):
        path = build(self, train, tag)
        log("path", tag=tag, positions=len(path), entries=len(self._cache),
            targeted=sum(c.targeted is not None for c in path),
            submodel=sum(c.submodel is not None for c in path))
        return path

    ct._Selector.__init__ = start
    ct._Selector.build_path = inspect_path
    log("expected", entries=211 if task == "mutant" else 21, positions=21,
        targeted=0, submodel=0, psi="unchanged between arms")
    text = replace_once(source("cache"), "((5000, 20), (20000, 20), (20000, 40))", "((5000, 20),)")
    env = execute("cache", text)
    log("estimate", psi=env["r"]["ate"].psi)


class LearnerReached(BaseException):
    """Stop at entry. The wide preflights must never run the search or solver."""


def route():
    from harness import data, learners
    from harness.routes import Context

    name, spec, builder, expectation = {
        "warn": ("ctmle", "greedy", "build", "search count warning before first L0 fit"),
        "order": ("ctmle", "greedy", "build", "first L0 fit without search-count warning"),
        "wide": ("atmle", "wide", "atmle", "plan states bytes, expect named selection guard before learner"),
        "solver": ("atmle", "solver", "atmle", "finite trial estimate, completed L0 fits"),
        "ipsi": ("ipsi", "guard", "build", "completed L0 fits and nonempty contrast report"),
        "tiny": ("ipsi", "guard", "build", "named one-byte memory refusal, no L0 fit"),
    }[task]
    cell = json.loads(source(spec))
    config = cell["data"]
    options = cell.get("route_options", {})
    budget = cell.get("max_memory_bytes")
    if task == "order":
        options["strategy"] = "ordered"
    if task == "solver":
        config.update(n=600, p=10)
    if task in {"ipsi", "tiny"}:
        config.update(n=10000)
        budget = 1 if task == "tiny" else budget
    log("expected", observation=expectation, data=config, options=options, n_jobs=1, budget=budget)
    frame, truth = data.make(**config, seed=0, n_truth=1000)
    ctx = Context(frame=frame, truth=truth, learners=learners.learner_set("L0"),
                  options=options, n_jobs=1, random_state=0, max_memory_bytes=budget)
    workload = execute(name)[builder](ctx)
    log("build", design_bytes=workload.design_bytes, rss=process.memory_info().rss)
    attempt = 0
    original = learners._InstrumentedBase._fit

    def first(self, *args, **kw):
        nonlocal attempt
        attempt += 1
        if attempt == 1:
            log("first_learner", phase=phase)
        if task in {"warn", "order", "wide", "tiny"}:
            raise LearnerReached()
        return original(self, *args, **kw)

    learners._InstrumentedBase._fit = first
    phase = "plan"
    start = time.monotonic()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            plan = workload.plan()
            log("plan", fits=plan.total_fits, peak_bytes=plan.peak_bytes,
                exact=plan.exact, notes=plan.notes, searches=plan.searches, attempted=attempt)
            caught.clear()
            phase = "fit"
            start = time.monotonic()
            result = workload.fit()
            elapsed = time.monotonic() - start
            log("fit", seconds=elapsed, attempts=attempt,
                completed=sum(e["call"] == "fit" for e in learners.CALLS),
                learner_seconds=sum(e["seconds"] for e in learners.CALLS))
            phase = "report"
            report = workload.report(result)
            log("report", rows=len(report), text=str(report)[:2400])
        except LearnerReached:
            log("intentional_stop", phase=phase, attempts=attempt)
        except Exception as exc:
            log("exception", phase=phase, kind=type(exc).__name__, message=str(exc)[:3000],
                attempts=attempt, seconds=time.monotonic() - start)
        finally:
            log("warnings", phase=phase, messages=list(dict.fromkeys(
                (w.category.__name__, str(w.message)[:2000]) for w in caught))[:15])


def rank():
    # Execute just one archived CHILD directly under one(). Never spawn the historical driver.
    text = source("rank").split("CHILD = r'''", 1)[1].split("'''", 1)[0]
    m = task[-2:]
    keep = str(int(task.startswith("keep")))
    sys.argv = ["rank", "20000", "20", m, keep, "0"]
    log("expected", counted="matches plan if exact", entries=int(m),
        comparison="identical estimates and adjusted p-values at each m across retention")
    env = execute("rank", text)
    result = env["res"]
    log("entries", exact=env["plan"].exact, kept=len(result.kept_fits),
        values=[(r.candidate, r.estimate.psi, r.adjusted_pvalue) for r in result.entries])


def run():
    if task == "price":
        log("expected", observation="four plans, inspect searches separately from default_core_hours")
        execute("price")
    elif task == "basis":
        log("expected", observation="encoded p=100 wider than codes, two rows transformed")
        execute("basis")
    elif task in {"mean", "contrast", "tensor", "sieve"}:
        name = "long" if task in {"mean", "contrast"} else "user"
        sys.argv = [name, f"regime_{task}" if name == "long" else task]
        log("expected", observation="named R-D4 oversize refusal at both plan and fit, no raw MemoryError")
        execute(name)
    elif task in {"cache", "mutant"}:
        cache()
    elif task.startswith(("keep", "drop")):
        rank()
    else:
        route()


def sample():
    global peak, children
    while True:
        try:
            group = process.children(recursive=True)
            children = max(children, len(group))
            peak = max(peak, sum(p.memory_info().rss for p in [process, *group]))
        except psutil.NoSuchProcess:
            pass
        if done.wait(0.05):
            return


if __name__ == "__main__":
    process = psutil.Process()
    done = threading.Event()
    peak = children = 0
    thread = threading.Thread(target=sample, daemon=True)
    thread.start()
    log("start", address_limit=int(cap))
    try:
        run()
    finally:
        done.set()
        thread.join()
        log("resources", sampled_tree_rss=peak, max_children=children,
            peak_self_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
