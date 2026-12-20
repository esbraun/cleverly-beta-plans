"""Historical standalone repros. Only the transformations shown below are applied."""
import functools
import weakref

from res_mid import (calls, count, execute, group, log, mark, named_refusal, plan_record, process,
                     replace, sentinel, source, task)


def gformula():
    from cleverly.longitudinal.gformula import ModelBook

    nodes = int(task[-1])
    original = ModelBook.projection
    blocks = ModelBook.curve_blocks
    live, streamed = [], []
    high = [0, 0]

    def observe(array, refs, index):
        refs[:] = [ref for ref in refs if ref() is not None]
        refs.append(weakref.ref(array))
        high[index] = max(high[index], len(refs))
        return array

    def projection(*args, **kwargs):
        return observe(original(*args, **kwargs), live, 0)

    def curve(*args, **kwargs):
        calls["curve_blocks"] += 1
        for value in blocks(*args, **kwargs):
            yield observe(value, streamed, 1)

    ModelBook.projection = projection
    ModelBook.curve_blocks = curve
    text = replace(source("gf.py"), "tracemalloc.start()", "mark('fit')\ntracemalloc.start()")
    if nodes == 3:
        text = replace(text, "p=p, seed=0", "p=p, seed=0, nodes=3")
    log("expected", nodes=nodes, simultaneous="no accumulated projection matrices, active curve blocks")
    env = execute("gf.py", (1500, 100), text=text)
    import pandas as pd
    width = pd.get_dummies(env["frame"][env["design"]["baseline"]], drop_first=True).shape[1]
    log("attribution", unique_projection_bytes=env["held"], traced_peak=env["peak"],
        peak_live_projections=high[0], peak_live_blocks=high[1], blocks=calls["curve_blocks"],
        encoded_baseline=width, history_bytes=8 * 1500 * (width + nodes * 11 + 1))


def mtp():
    text = replace(source("mtp.py"), "tracemalloc.start()", "mark('fit')\ntracemalloc.start()")
    log("expected", treatment=task, guard="in-range prediction covers traced call")
    env = execute("mtp.py", (20000, 10, 1, task), text=text)
    log("traced", bytes=env["peak"], predictions=[x.predicted for x in env["captured"]])


def drift():
    text = source("drift.py")
    if task == "drift25":
        text = replace(text, "30000, 20, 98", "30000, 25, 98")
    text = replace(text, "    tracemalloc.start()", "    mark('fit')\n    tracemalloc.start()")
    log("expected", intervals=int(task[-2:]), targets="two arms by four fixed horizons",
        memory="check live carryover, phase peaks and total separately")
    env = execute("drift.py", text=text)
    log("drift", phases=env["phases"], traced=env["overall"])


def search():
    from cleverly.longitudinal import collaborative as c
    from cleverly.longitudinal.estimator import _SequentialEstimator

    pre = task == "search"
    args = (100000, 100, "all", 1, 0) if pre else (2000, 20, int(task[1:]), 1, 0)
    for method in ("solve_per_horizon", "_logistic", "_logistic_blocked"):
        count(c, method)
    if pre:
        sentinel(_SequentialEstimator, "_fit_preflighted")
    text = replace(source("cost.py"), "t0 = time.perf_counter(); plan", "mark('plan')\nt0 = time.perf_counter(); plan")
    text = replace(text, 'print("PLAN", repr(plan)[:2000])', 'plan_record(plan)\nmark("fit")')
    if pre:
        # Leave warnings in the outer collector when the sentinel exits.
        text = text.split("with warnings.catch_warnings(record=True) as w:", 1)[0]
        text += 'study.estimate(est, **kw)\nraise RuntimeError("missed sentinel")\n'
    log("expected", args=args, pairs=4872480 if pre else 10344, solves="within inclusive bounds",
        horizon_count=20 if pre else 1, location=args[2],
        expensive="R0 warns before training and names cheaper alternatives")
    env = execute("cost.py", args, text=text, plan_record=plan_record)
    log("selection", records=[(str(k), rec.candidate_pairs, rec.target_solves)
                               for k, rec in (env["sel"] or {}).items()],
        fit_warnings=list(dict.fromkeys(str(w.message)[:2000] for w in env["w"]))[:12])


def retention():
    from cleverly.longitudinal import collaborative as c

    original = c._logistic_blocked

    def inspect(design, target, weights):
        log("stack", rows=design.n_rows, cols_with_intercept=design.n_columns,
            block_rows=design.block_rows, all_bytes=8 * design.n_rows * design.n_columns,
            historical_bytes=8 * design.n_rows * (design.n_columns - 1))
        return original(design, target, weights)

    c._logistic_blocked = inspect
    text = replace(source("g2.py"), "base = rss_gb()", "base = rss_gb()\nmark('g2')")
    text = replace(text, 'mech.treatment("full"', 'mark("g1")\nmech.treatment("full"')
    n = 1000 * int(task[1:])
    log("expected", n=n, stack="one blocked g2 fit, separate g1", r0_limit=3000000000)
    execute("g2.py", (n, 100, 1), text=text)


def network():
    import math
    from cleverly.learners.torch import TDTransformer, transformer
    from cleverly.longitudinal import _memory_guard as guard
    from cleverly.longitudinal.estimator import _SequentialEstimator

    count(TDTransformer, "fit_panel")
    original = guard.check_fit
    predictions = []

    def check(*args, **kwargs):
        try:
            result = original(*args, **kwargs)
        except guard.LongitudinalMemoryError as error:
            log("refused", predicted=error.predicted, budget=error.budget, message=str(error))
            raise
        log("predicted", predicted=result.predicted, joint=result.joint, recursion=result.recursion)
        predictions.append(result.predicted)
        return result

    guard.check_fit = check
    if task == "trace":
        train = transformer.train

        def training(torch, module, loss, batch, *args, **kwargs):
            sizes = {"training": 0, "evaluation": 0}

            def observe(rows):
                phase = "training" if module.training else "evaluation"
                sizes[phase] = max(sizes[phase], rows.numel())
                calls[phase] += 1
                calls[phase + "_rss"] = max(calls[phase + "_rss"], process.memory_info().rss)
                return batch(rows)

            result = train(torch, module, loss, observe, *args, **kwargs)
            log("batches", max_rows=sizes, eval_limit=kwargs.get("eval_rows"),
                threads=torch.get_num_threads())
            return result

        transformer.train = training
        text = replace(source("trace.py"), 'wrap(TDTransformer, "_fit_tensors", "TDTransformer._fit_tensors")',
                       'wrap(TDTransformer, "_fit_batches", "TDTransformer._fit_batches")\n'
                       'wrap(tr, "train", "transformer.train, incl epoch evaluation")')
        text = replace(text, "before = proc.memory_info().rss", "mark('fit')\nbefore = proc.memory_info().rss")
        log("expected", network="tiny, 5000, category", phases="training, tokenization, prediction")
        execute("trace.py", (5000,), text=text)
        assert calls["training"] and calls["evaluation"] and calls["fit_panel"]
    else:
        observed = {}

        def checked_fit(label, est, data, design, budget):
            mark(label, budget=budget)
            assert label not in observed and est.max_memory_bytes == budget
            before = calls["fit_panel"]
            predictions.clear()
            try:
                result = est.fit(data, **design)
            except guard.LongitudinalMemoryError as exc:
                named_refusal(exc, budget, label)
                assert calls["fit_panel"] == before
                observed[label] = "refused"
                raise
            assert budget > 2**20 and predictions and max(predictions) <= budget
            assert calls["fit_panel"] > before
            assert len(result) and all(math.isfinite(float(e.psi)) for e in result.values())
            observed[label] = "fitted"
            log("joint_complete", label=label, budget=budget, fitted=calls["fit_panel"] - before,
                predictions=predictions, estimates=len(result))

        text = source("guard.py")
        if task == "admit":
            text = replace(text, "(200 * 2**20, 500 * 2**20)", "(4096 * 2**20,)")
            text = text.split("# Control: the same call", 1)[0]
        # The archive swallows all exceptions. Keep only its typed refusal printouts.
        assert text.count("except Exception as err:") == (2 if task == "guard" else 1)
        text = text.replace("except Exception as err:", "except GuardError as err:")
        text = replace(text, "make(budget).fit(frame, **truth.design)",
                       'checked_fit(f"joint-{budget}", make(budget), frame, truth.design, budget)')
        if task == "guard":
            text = replace(text, "for name, est in (", "stop_admission()\nfor name, est in (")
            text = replace(text, "est.fit(frame, **truth.design)",
                           "checked_fit(name, est, frame, truth.design, 2**20)")
        log("expected", network="tiny, 2000", budgets="1 MiB refuses, 4 GiB admits, check intermediate")
        execute("guard.py", (2000,), text=text, checked_fit=checked_fit,
                GuardError=guard.LongitudinalMemoryError,
                stop_admission=lambda: sentinel(_SequentialEstimator, "_fit_preflighted"))
        log("guard_outcomes", observations=observed)
        if task == "guard":
            assert set(observed) == {"shipped LTMLE (GLM)", "joint LTMLE",
                                     f"joint-{200 * 2**20}", f"joint-{500 * 2**20}"}
            assert observed["shipped LTMLE (GLM)"] == observed["joint LTMLE"] == "refused"
        else:
            assert observed == {f"joint-{4096 * 2**20}": "fitted"}


def visits():
    from cleverly.survival import longitudinal as L

    if task.startswith("nu"):
        original_rows = L.nuisance.treatment_rows
        shapes = set()

        def record_rows(*args, **kw):
            result = original_rows(*args, **kw)
            shapes.add(result.shape)
            return result

        L.nuisance.treatment_rows = record_rows
        original_cap = L._Fit._fit_cap
        completed = []

        def observe_cap(self, cap):
            calls["_fit_cap"] += 1
            result = original_cap(self, cap)
            completed.append(cap)
            return result

        L._Fit._fit_cap = observe_cap
        # Verify the archived cutoff still precedes any continuation models.
        sentinel(L._Fit, "_fit_continuation")
        text = source("nuisance.py")
        if task == "nu50":
            text = replace(text, "for j in range(extra):", "extra = 47\nfor j in range(extra):")
        text = replace(text, "    raise Stop", '    calls["cutoff"] += 1\n    raise Stop')
        text = replace(text, "t = time.perf_counter()", "mark('fit')\nt = time.perf_counter()")
        log("expected", n=10000, stop="after cap fits, before continuation and walk")
        env = execute("nuisance.py", (10000, 97), text=text, calls=calls)
        log("nuisance", cap_entries=calls["_fit_cap"], completed=completed, reached=env["reached"],
            cutoff_entries=calls["cutoff"], shapes=len(shapes),
            max_treatment_shape=max(shapes, key=lambda s: s[0] * s[1], default=None),
            frame_bytes=int(env["frame"].memory_usage(deep=True).sum()),
            historical_design_bytes=len(env["frame"]) * (2 * (3 + env["extra"] + 4) + 1) * 8)
        assert calls["_fit_cap"] == len(completed) > 0
        assert env["reached"] is True and calls["cutoff"] == 1
        assert any(rows > 0 and width > 0 for rows, width in shapes)
        assert env["guard"]["streamed_MB"] > 0 and env["guard"]["whole_MB"] > 0
        return

    pre = task.endswith("price")
    n = 100000 if pre else (1000 if task.endswith("1000") else 500)
    budget = 80000000 if task == "low500" else 0
    text = source("visits.py")
    if task.startswith("day"):
        # Same exact continuous-time draw. The archived sample_day uses a different law.
        text = replace(text, "cols = dict(laws.COLUMNS)", "cols = dict(laws.COLUMNS, resolution=1.0)")
    if pre:
        sentinel(L._Fit, "_fit_cap")
        text = replace(text, "res = est.fit(frame, **cols)",
                       "mark('plan')\nplan_record(est.planned_fits(frame, **cols))\n"
                       "mark('fit')\nres = est.fit(frame, **cols)")
    else:
        # Log the chosen residency during this fit, without a second plan/build.
        original = L._Fit._layout

        @functools.wraps(original)
        def layout(self, *a, **kw):
            out = original(self, *a, **kw)
            log("cache", resident=self.resident, predicted=self.predicted, memory=self.memory)
            return out

        L._Fit._layout = layout
        text = replace(text, "t0 = time.perf_counter()", "mark('fit')\nt0 = time.perf_counter()")
    log("expected", n=n, budget=budget, resolution=1 if task.startswith("day") else None,
        observation="R0 priced before nuisance or completed small cell, budget invariance")
    execute("visits.py", ("ct", n, 97 if pre else 0, "always,never", budget), text=text,
            plan_record=plan_record)


def fixed():
    mark("data")
    if group == "fixed":
        (gformula if task.startswith("gf") else drift if task.startswith("drift") else mtp)()
    elif group == "choice":
        (retention if task.startswith("g") else search)()
    elif group == "deep":
        network()
    else:
        visits()
