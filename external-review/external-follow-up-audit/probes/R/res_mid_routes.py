"""One archived harness route per invocation, with isolated data, plan and fit readings."""
import json
import math
import os
import time

from res_mid import (archive, execute, group, log, mark, named_refusal, plan_record, process,
                     sentinel, source, task)


def describe():
    config = dict(family="longitudinal", n=10000, p=100)
    name, builder, options, learner = "long", "build", {}, "L0"
    pre = False
    jobs, budget = 1, None
    if group == "cat":
        pre = task in {"default", "cheap"}
        config.update(categorical="codes", n=100000 if pre else 2000)
        if task == "default":
            learner = "default"
        elif not pre:
            learner, jobs = "L1", int(task[-1])
    elif group == "panel":
        if task in {"sdr", "end"}:
            name = "sdr"
            options["repeated"] = task == "sdr"
        elif task.startswith("ipw"):
            name = "ipw"
            config.update(n=100000, nodes=int(task[-1]))
            options["method"] = "ipw"
        else:
            name, builder = "panel", task[:-1]
            config.update(censoring=builder == "learned", nodes=int(task[-1]))
    elif group == "hazard":
        low = task in {"tiny8", "node8"}
        eight = task.endswith("8")
        config.update(family="discrete_survival", n=100000 if eight else 10000,
                      categorical="codes", n_truth=100000, intervals=8 if eight else 25 if task == "dr25" else 20)
        name = "survival"
        options["model"] = ("drtmle" if task.startswith("dr") else
                            "iterated_mean" if task.startswith("iter") else "hazard")
        options["pooled"] = task in {"tiny8", "pool8", "pooled", "iterpool"}
        if low:
            budget = 1
    elif group == "deep":
        spec = json.loads(source(task + ".json"))
        assert spec["seed"] == 0 and spec["learner"] == "L0" and spec["max_memory_bytes"] is None
        name, options, config, jobs = "deep", spec["route_options"], spec["data"], spec["n_jobs"]
    elif group == "walk":
        pre = task in {"grid", "binned"}
        name = "point"
        config.update(family="point", categorical="codes", outcome="binary", n=100000 if pre else 10000)
        if pre:
            options["treatment"] = "cell"
        if task == "budget10":
            budget = 10**9
    else:
        raise ValueError(group)
    return name, builder, config, options, learner, jobs, budget, pre


def ipw():
    import numpy as np
    from cleverly.longitudinal import baselines

    original = baselines._mechanism_factors

    def inspect(data, mechanism):
        factors = original(data, mechanism)
        log("factors", n=data.n, nodes=[f.node for f in factors],
            arrays=[{k: (v.shape, v.nbytes) for k, v in vars(f).items()
                     if isinstance(v, np.ndarray)} for f in factors])
        return factors

    baselines._mechanism_factors = inspect


def point(scope):
    import numpy as np

    original = scope["frame_for"]

    def draw(ctx):
        frame, base = original(ctx)
        if task in {"binned", "tied10"}:
            frame["time"] = np.ceil(10 * frame["time"]) / 10
        log("grid", distinct=frame["time"].nunique(), event_times=frame.loc[
            (frame["event"] > 0) & (frame["time"] <= 2), "time"].nunique())
        return frame, base

    scope["frame_for"] = draw


def summarize_calls(directory):
    events = [json.loads(line) for path in directory.glob("learner-*.jsonl")
              for line in path.read_text().splitlines()]
    if not events:
        log("no_harness_calls")
        return
    end = union = 0.0
    for e in sorted(events, key=lambda x: x["t0"]):
        a, b = e["t0"], e["t0"] + e["seconds"]
        union += max(0, b - max(a, end))
        end = max(end, b)
    trained = [e for e in events if e["call"] == "fit"]
    log("learner_calls", completed=len(trained), timed_calls=len(events), union_seconds=union,
        processes=len({e["pid"] for e in events}), thread_observation="plan and peak OS thread counts",
        largest_fit_cells=max((e["rows"] * e["cols"] for e in trained), default=0),
        shapes=sorted({(e["rows"], e["cols"]) for e in trained})[:30])


def route():
    from harness import data, learners
    from harness.routes import Context
    from cleverly.longitudinal import _memory_guard as guard
    from cleverly.longitudinal.estimator import _SequentialEstimator
    from cleverly.survival import ContinuousSurvivalTMLE

    name, builder, config, options, learner, jobs, budget, pre = describe()
    expectation = ("before any learner inspect cost and alternatives" if pre else
                   "named budget refusal before learner" if budget == 1 else
                   "completed cold fit with nonempty report, inspect peak against designs")
    log("expected", observation=expectation, route=name, builder=builder, data=config, options=options,
        learner=learner, jobs=jobs, seed=0, budget=budget,
        catboost={"threads": 1, "iterations": 50, "depth": 6} if learner == "L1" else None)
    directory = archive / (task + "-learner")
    directory.mkdir()
    os.environ[learners.LOG_ENV] = str(directory)
    mark("data")
    frame, truth = data.make(**config, seed=0)
    mark("build", bytes=int(frame.memory_usage(deep=True).sum()))
    selected = learners.learner_set(learner, seed=0, catboost_threads=1, catboost_iterations=50)
    ctx = Context(frame, truth, selected, options, jobs, 0, budget)
    scope = execute(name + ".py")
    if name == "ipw":
        ipw()
    elif name == "point":
        point(scope)
    if pre or budget == 1:
        sentinel(learners._InstrumentedBase, "_fit")
        if name == "point":
            sentinel(ContinuousSurvivalTMLE, "_initial")
        else:
            sentinel(_SequentialEstimator, "_fit_preflighted")
    workload = scope[builder](ctx)
    design = workload.design_bytes or data.design_bytes(frame, truth)
    dense_stack = (8 * len(frame) * config["intervals"] * (config["p"] + 2)
                   if options.get("pooled") else None)
    mark("plan", historical_design=design, full_stack_bytes=dense_stack)
    refused = set()
    try:
        if workload.plan is not None:
            try:
                plan_record(workload.plan())
            except guard.LongitudinalMemoryError as exc:
                if budget != 1:
                    raise
                named_refusal(exc, 1, "plan")
                refused.add("plan")
        mark("fit")
        t = time.perf_counter()
        try:
            result = workload.fit()
        except guard.LongitudinalMemoryError as exc:
            if budget != 1:
                raise
            named_refusal(exc, 1, "fit")
            refused.add("fit")
            assert refused == {"plan", "fit"} and not learners.CALLS
            log("guard_pair", observations=sorted(refused), budget=1, learner_entries=0)
            return
        log("fit_complete", wall=time.perf_counter() - t, rss=process.memory_info().rss)
        assert not pre and budget != 1
        mark("report")
        if workload.measure is not None:
            log("measured", values=workload.measure(result))
        if group in {"cat", "walk", "deep"}:
            log("estimates", values={str(k): (repr(float(e.psi)), repr(float(e.variance)))
                                     for k, e in result.items()})
            if group == "deep":
                assert len(result) and all(math.isfinite(float(e.psi)) for e in result.values())
        report = workload.report(result)
        log("report_complete", rows=len(report), text=str(report)[:2400])
        assert len(report) > 0
    finally:
        summarize_calls(directory)
