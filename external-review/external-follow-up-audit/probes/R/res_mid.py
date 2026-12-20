"""Fresh-process resource instrumentation for the frozen X163–171 cold witnesses."""
import dataclasses
import functools
import json
import os
import resource
import sys
import threading
import time
import warnings
from collections import Counter
from pathlib import Path

import psutil

group, task, directory, checkout = sys.argv[1:]
archive, root = Path(directory), Path(checkout)
sys.path[:0] = [str(Path(__file__).resolve().parent), str(archive / "lib"), str(root)]
sys.modules["res_mid"] = sys.modules[__name__]
process = psutil.Process()
stop = threading.Event()
lock = threading.Lock()
phase = "setup"
samples = {}
calls = Counter()
clock = time.perf_counter()


def log(stage, **kw):
    print(json.dumps({"case": task, "stage": stage, "s": round(time.perf_counter() - clock, 4),
                      **kw}, default=str), flush=True)


def mark(name, **kw):
    global phase
    with lock:
        phase = name
    log(name, rss=process.memory_info().rss, available=psutil.virtual_memory().available, **kw)


def sample():
    while True:
        name = phase
        rss = pss = threads = 0
        children = process.children(recursive=True)
        for proc in [process, *children]:
            try:
                info = proc.memory_full_info()
                rss += info.rss
                pss += info.pss
                threads += proc.num_threads()
            except psutil.NoSuchProcess:
                continue
        with lock:
            if name == phase:
                peak = samples.setdefault(name, dict(rss=0, pss=0, threads=0, children=0, count=0))
                for key, value in dict(rss=rss, pss=pss, threads=threads, children=len(children)).items():
                    peak[key] = max(peak[key], value)
                peak["count"] += 1
        if rss >= 20 * 2**30:
            log("summed_rss_ceiling", rss=rss)
            os._exit(77)  # short.sh reaps the isolated process group
        if stop.wait(0.05):
            return


def source(name):
    return (archive / name).read_text(encoding="utf-8")


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"expected one occurrence of {old!r}")
    return text.replace(old, new)


def execute(name, args=(), *, text=None, **extra):
    path = str(archive / name)
    sys.argv = [path, *map(str, args)]
    scope = {"__name__": "archived", "__file__": path, "log": log, "mark": mark, **extra}
    exec(compile(source(name) if text is None else text, path, "exec"), scope)
    return scope


def plan_record(plan):
    if plan is None:
        log("unavailable_plan")
        return
    log("price", fits=plan.total_fits, exact=plan.exact, peak=plan.peak_bytes,
        default_core_hours=plan.default_core_hours, threads=plan.threads,
        notes=plan.notes, search=[dataclasses.asdict(s) for s in plan.search_work],
        serial=[dataclasses.asdict(s) for s in plan.serial_work],
        walk=[dataclasses.asdict(w) for w in plan.walk])


class PreflightStop(BaseException):
    """A planned exit immediately before any training."""


def sentinel(owner, method):
    original = getattr(owner, method)

    @functools.wraps(original)
    def halt(*args, **kwargs):
        raise PreflightStop(f"{owner.__name__}.{method}")

    setattr(owner, method, halt)


def count(owner, name):
    original = getattr(owner, name)

    @functools.wraps(original)
    def counted(*args, **kwargs):
        calls[name] += 1
        return original(*args, **kwargs)

    setattr(owner, name, counted)


def preflight():
    import numpy as np
    import cleverly
    from harness import data, learners, routes
    from threadpoolctl import threadpool_info

    assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
    for module in data, learners, routes:
        assert Path(module.__file__).resolve().parent == archive / "lib" / "harness"
    assert len(os.sched_getaffinity(0)) >= 8
    assert psutil.virtual_memory().available >= 24 * 2**30
    for path in archive.glob("*.py"):
        compile(source(path.name), str(path), "exec")
    if group == "deep":
        import torch
        from cleverly.learners.torch import transformer as tr
        assert torch.version.cuda is None and torch.get_num_threads() == 1
        log("torch", version=torch.__version__, threads=torch.get_num_threads())
        assert hasattr(tr.TDTransformer, "_fit_batches")
    if group == "cat":
        import catboost
        log("catboost", version=catboost.__version__)
    if group == "visits":
        from tests.studies import continuous_time_longitudinal, continuous_time_longitudinal_law
    if group == "fixed":
        from tests.studies import longitudinal_mtp_common
    pools = [(x["internal_api"], x["num_threads"]) for x in threadpool_info()]
    log("preflight", sources=source("sources").splitlines(), pools=pools)
    assert all(n == 1 for _, n in pools)
    # Positive controls in the disposable preflight process, outside every fit.
    mark("control")
    before = process.memory_info().rss
    held = [np.ones((32768, 64), dtype=float) for _ in range(9)]
    time.sleep(0.5)
    one = held[0].nbytes
    delta = samples["control"]["rss"] - before
    from cleverly.longitudinal import collaborative as c
    count(c, "_logistic")
    x = np.linspace(-1, 1, 80)[:, None]
    for _ in range(3):
        c._logistic(x, np.arange(80) % 2, np.ones(80))
    log("planted", designs=delta / one, newton_entries=calls["_logistic"])
    assert delta > 8 * one and calls["_logistic"] == 3


def run():
    from cleverly.survival._memory import ContinuousSurvivalMemoryError
    from res_mid_fixed import fixed
    from res_mid_routes import route

    try:
        if task.startswith("check-"):
            preflight()
        elif group in {"fixed", "choice", "visits"} or task in {"guard", "admit", "trace"}:
            fixed()
        else:
            route()
    except ContinuousSurvivalMemoryError as exc:
        if task not in {"budget10", "low500"}:
            raise
        log("explicit_budget_refusal", phase=phase, predicted=exc.predicted,
            budget=exc.budget, message=str(exc))


if __name__ == "__main__":
    ceiling = 16 * 2**30
    resource.setrlimit(resource.RLIMIT_AS, (ceiling, ceiling))
    log("start", group=group, address_ceiling=ceiling, tree_ceiling=20 * 2**30)
    sampler = threading.Thread(target=sample, daemon=True)
    sampler.start()
    try:
        with warnings.catch_warnings(record=True) as messages:
            warnings.simplefilter("always")
            try:
                run()
            except PreflightStop as exc:
                log("intentional_stop", before=str(exc), phase=phase)
            finally:
                log("warnings", count=len(messages), distinct=list(dict.fromkeys(
                    (w.category.__name__, str(w.message)[:2000]) for w in messages))[:25])
    finally:
        alive = sampler.is_alive()
        stop.set()
        sampler.join()
        log("resources", phases=samples, counters=dict(calls), sampler_alive=alive,
            peak_self=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
    assert alive and samples
    print(f"finished {task}", flush=True)
