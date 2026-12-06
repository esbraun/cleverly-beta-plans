"""Assert that instrumented learners take the same route as bare ones (plan section 4).

For each composition in ``compositions.py`` and each learner set (L0, L1, the oracle where the
composition's designs allow it) this fits twice on the same data and seed, once with the bare
learners and once with ``learners.instrument`` around each, and checks:

1. ``cleverly._support.nuisance_class`` reads the same class for the bare and the wrapped learner;
2. the fit-keyword readings the library routes on (``supports_sample_weight``,
   ``names_sample_weight``, ``accepts_groups``, ``accepts_units``, ``estimator_type``) agree;
3. ``to_frame()`` is identical, every column and value, including the support labels and their
   reasons; or both fits raise the same exception type and message;
4. the wrapped fit logged learner calls (the instrumentation was on the path).

For L1 the bare comparator is CatBoost itself; for L0 and the oracle, the un-instrumented class.
L1 runs at 30 iterations here: the check is of routing, not of cost. Exit status 1 on any
mismatch. ``python -m harness wrappers`` runs it.
"""

from __future__ import annotations

import time
import warnings
from typing import Any

import pandas as pd


def _readings(learner: Any) -> dict[str, Any]:
    from cleverly._support import nuisance_class
    from cleverly.learners._fitting import (
        accepts_groups,
        accepts_units,
        estimator_type,
        names_sample_weight,
        supports_sample_weight,
    )

    return {
        "nuisance_class": nuisance_class(learner),
        "supports_sample_weight": supports_sample_weight(learner),
        "names_sample_weight": names_sample_weight(learner),
        "accepts_groups": accepts_groups(learner),
        "accepts_units": accepts_units(learner),
        "estimator_type": estimator_type(learner),
    }


def _outcome(fn: Any) -> tuple[str, Any]:
    try:
        result = fn()
    except Exception as exc:  # noqa: BLE001 - a refusal must match too
        return "raised", (type(exc).__name__, str(exc))
    return "fit", result.to_frame()


def check(comp: Any, learner_name: str, n: int, seed: int = 0) -> dict[str, Any]:
    from harness import compositions as C
    from harness import learners as L

    built = C.build(comp, n, seed)
    _, frame, truth = built
    truth_name = L.register_truth(f"wrap-{comp.name}", frame, truth)
    kw = {"truth": truth_name, "seed": seed, "catboost_iterations": 30}
    bare = L.learner_set(learner_name, instrumented=False, **kw)
    wrapped = L.learner_set(learner_name, instrumented=True, **kw)
    problems: list[str] = []
    for task in ("regression", "classification"):
        a, b = _readings(bare[task]), _readings(wrapped[task])
        if a != b:
            problems.append(f"{task} readings differ: bare {a} wrapped {b}")
    start = len(L.CALLS)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        kind_a, out_a = _outcome(lambda: C.fit(comp, bare, n, seed, built))
        mid = len(L.CALLS)
        kind_b, out_b = _outcome(lambda: C.fit(comp, wrapped, n, seed, built))
    if mid != start:
        problems.append("the bare fit logged calls (it was instrumented)")
    if kind_b == "fit" and len(L.CALLS) == mid:
        problems.append("the wrapped fit logged no learner call")
    if kind_a != kind_b:
        problems.append(f"bare {kind_a} {out_a if kind_a == 'raised' else ''} but wrapped {kind_b} "
                        f"{out_b if kind_b == 'raised' else ''}")
    elif kind_a == "raised":
        if out_a != out_b:
            problems.append(f"different refusals: {out_a} vs {out_b}")
    else:
        try:
            pd.testing.assert_frame_equal(out_a, out_b, check_exact=True)
        except AssertionError as exc:
            problems.append(f"to_frame differs: {str(exc)[:600]}")
    return {"composition": comp.name, "learner": learner_name, "outcome": kind_a,
            "detail": out_a if kind_a == "raised" else None, "problems": problems}


def main(n: int = 1500, only: list[str] | None = None) -> int:
    from harness import compositions as C

    failures = 0
    for comp in C.by_name(only):
        for learner_name in ("L0", "L1", *(("oracle",) if comp.oracle else ())):
            t0 = time.perf_counter()
            row = check(comp, learner_name, n)
            status = "MISMATCH" if row["problems"] else "same"
            failures += bool(row["problems"])
            note = f" ({row['detail'][0]}: {row['detail'][1][:120]})" if row["detail"] else ""
            print(f"{status:8s} {comp.name:28s} {learner_name:7s} {row['outcome']}{note} "
                  f"[{time.perf_counter() - t0:.1f}s]", flush=True)
            for problem in row["problems"]:
                print(f"         - {problem}")
    print(f"{failures} mismatches")
    return 1 if failures else 0
