"""Untimed guard and array witnesses. Run under the outer guard in H-ladder-2.md."""
from functools import wraps
import json
import os
import sys

import ladder

os.environ.update(ladder.THREADS)
import numpy as np
import cleverly as cl

ladder.cl = cl
ladder.np = np
ladder.n, ladder.p = 12000, 100
ladder.calls = []
original_meter = ladder.meter


def witness(columns, candidates):
    """Greedily select disjoint, exact, row-aligned float64 baseline blocks."""
    chosen = []
    sources = []
    n, p = len(columns[0]), len(columns)
    for source, x in candidates:
        while isinstance(x, np.ndarray):
            if x.ndim == 2 and x.dtype == np.float64:
                matrix = x if x.shape[0] == n else x.T
                if matrix.shape[0] == n and matrix.shape[1] >= p:
                    for start in range(matrix.shape[1] - p + 1):
                        view = matrix[:, start:start + p]
                        if (any(np.shares_memory(view, c) for c in columns)
                                or any(np.shares_memory(view, v) for v in chosen)):
                            continue
                        if all(np.array_equal(view[:, j], col) for j, col in enumerate(columns)):
                            chosen.append(view)
                            sources.append([source, list(matrix.shape), start])
            x = x.base
            source += ".base"
    return sources


def stack(x):
    yield "learner_input", x
    frame = sys._getframe(1)
    while frame is not None:
        module = frame.f_globals.get("__name__", "")
        if module.startswith("cleverly."):
            for name, item in frame.f_locals.items():
                if isinstance(item, np.ndarray):
                    yield f"{module}.{frame.f_code.co_name}:{name}", item
        frame = frame.f_back


def observe(method):
    measured = original_meter(method)

    @wraps(method)
    def sampled(self, x, *args, **kwargs):
        sources = witness(columns, stack(x))
        if len(sources) > len(best):
            best[:] = sources
        return measured(self, x, *args, **kwargs)
    return sampled


def output(**record):
    print(json.dumps(record), flush=True)


def check_detector():
    probe = np.random.default_rng(402).normal(size=(100, 10))
    cols = list(probe.T)
    first = probe.copy()
    alias = [("input", probe), ("distinct", first), ("transpose", first.T),
             ("partial", first[:50].copy()), ("reordered", first[::-1].copy())]
    many = alias + [("planted", probe.copy()) for _ in range(8)]
    seen = [len(witness(cols, group)) for group in (alias, many)]
    output(stage="control", expected=[1, 9], observed=seen)
    if seen != [1, 9]:
        raise RuntimeError("disjoint-copy witness failed its controls")


def fit(budget, expected):
    ladder.calls.clear()
    best.clear()
    options = {} if budget is None else dict(max_memory_bytes=budget)
    reported = predicted = None
    try:
        # Go straight to estimate. An earlier plan refusal cannot satisfy this check.
        study = cl.CausalStudy(data, design=design)
        result = study.estimate(target, **opts, **options)
        observed = "completed"
        del result
    except cl.CleverlyError as exc:
        observed = type(exc).__name__
        predicted = getattr(exc, "predicted", None)
        reported = getattr(exc, "budget", None)
        predicted = None if predicted is None else int(predicted)
        reported = None if reported is None else int(reported)
    fits = sum(method == "fit" for _, _, _, method, *_ in ladder.calls)
    output(stage="estimate", family=family, level=level, n=ladder.n, p=ladder.p,
           seed=ladder.seed, budget=budget, expected=expected, observed=observed,
           reported_budget=reported, predicted=predicted, attempted=fits, calls=len(ladder.calls),
           observed_extra_blocks=len(best), sources=best)
    return observed, predicted, reported, fits, len(ladder.calls)


if __name__ == "__main__":
    if len(os.sched_getaffinity(0)) != 8 or ladder.psutil.virtual_memory().available < 5 * ladder.GIB:
        raise SystemExit("check affinity or available RAM")
    check_detector()
    ladder.meter = observe
    best = []
    for family in ("point", "long", "surv", "med", "imed"):
        for level in (("L0",) if family in ("point", "long", "surv") else ("L0", "L1")):
            ladder.family, ladder.level = family, level
            ladder.seed = 402 if family in ("point", "long", "surv") else 7319
            ladder.cat = dict(iterations=500, depth=6, thread_count=8, verbose=0,
                              random_seed=ladder.seed, allow_writing_files=False)
            data, design, target, opts = ladder.inputs()
            columns = [data[f"x{j}"].to_numpy(copy=False) for j in range(ladder.p)]
            if family in ("point", "long", "surv"):
                guard = "PointMemoryError" if family == "point" else "LongitudinalMemoryError"
                low = 2**20
                observed, boundary, reported, fits, calls = fit(low, guard)
                if (observed != guard or reported != low or calls or boundary is None
                        or not low < boundary <= ladder.GIB):
                    raise RuntimeError("inspect low-budget estimate")
                if fit(boundary - 1, guard) != (guard, boundary, boundary - 1, 0, 0):
                    raise RuntimeError("inspect boundary refusal")
            else:
                boundary = None
            observed, _, _, fits, _ = fit(boundary, "completed")
            if observed != "completed" or fits == 0:
                raise RuntimeError("inspect positive-budget or default estimate")
            del data, design, target, opts, columns
    output(stage="done")
