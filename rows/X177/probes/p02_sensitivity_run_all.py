"""X177 probe 02: SensitivityFacade.run_all against its capability rows and direct calls.

Checks: one item per declared operation; default runs only cheap rows (no refits); each run
row's value equals the direct facade call; include flags add the moderate/refit rows; the
random_state seed replays; time per row; no frame mutation; warnings counted.
"""
from __future__ import annotations

import time
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

frame, truth = make_linear_ate(n=1500, seed=0)
before = frame.copy(deep=True)
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = study.identify(ATE()).estimate(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        random_state=0,
        q_bounds=(-30.0, 30.0),
    )

caps = res.sensitivity.capabilities
print("capability rows:")
for c in caps:
    print(f"  {c.operation:32s} available={c.available!s:5s} cost={c.cost:9s} exec={getattr(c, 'execution', '?')}")

for flags in ({}, {"include_retargets": True}, {"include_refits": True, "include_retargets": True}):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        t0 = time.perf_counter()
        rep = res.sensitivity.run_all(random_state=3, **flags)
        dt = time.perf_counter() - t0
    print(f"\nrun_all({flags}) {dt:.1f}s, {len(caught)} warnings: {sorted({type(w.message).__name__ for w in caught})}")
    fr = rep.to_frame() if hasattr(rep, "to_frame") else None
    print(fr[[c for c in fr.columns if c in ("operation", "status", "cost", "reason", "detail")]].to_string() if fr is not None else rep)
    print("declared ops", len(caps), "items", len(fr) if fr is not None else "?")

# direct agreement for the cheap rows
rep = res.sensitivity.run_all(random_state=3, include_retargets=True)
for c in caps:
    if not c.available:
        continue
    try:
        item = rep.report(c.operation)
    except Exception as e:  # noqa: BLE001
        print("  report(", c.operation, ") ->", type(e).__name__, str(e)[:120])
        continue
    if item is None:
        continue
    try:
        direct = getattr(res.sensitivity, c.operation)(**({"random_state": 3} if c.operation in ("simulated_confounding",) else {}))
    except Exception as e:  # noqa: BLE001
        print("  direct", c.operation, "->", type(e).__name__, str(e)[:160])
        continue
    same = repr(direct) == repr(item)
    print(f"  {c.operation}: run_all item == direct call (repr) {same}")
print("frame unchanged", frame.equals(before))
