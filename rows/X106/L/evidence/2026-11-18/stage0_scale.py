"""Stage 0 at scale (plan 5, descriptive): each cache entry's counted bytes after a battery.

Usage: PYTHONPATH=<candidate>/src python stage0_scale.py {fixture,atmle} N
The fixture is stage.py's (the acceptance fixture) with workload W; the adaptive TMLE fit is
``KINDS["atmle"]``'s design at N rows with the default battery.  Counts are
``AssessmentCache.info()`` sizes, the walker W4 bounds.
"""

from __future__ import annotations

import dataclasses
import json
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

warnings.simplefilter("ignore")
from cleverly import ATE, CausalStudy, PointTreatment  # noqa: E402

kind, n = sys.argv[1], int(sys.argv[2])
start = time.perf_counter()
if kind == "fixture":
    rng = np.random.default_rng(20261115)
    w = rng.standard_normal((n, 4))
    logits = np.column_stack(
        [np.zeros(n), 0.4 * w[:, 0] - 0.2 * w[:, 1], -0.3 * w[:, 2] + 0.2 * w[:, 3]]
    )
    p = np.exp(logits)
    p /= p.sum(1, keepdims=True)
    a = (rng.random(n)[:, None] > p.cumsum(1)).sum(1)
    y = w @ np.array([1.0, 0.5, -0.5, 0.25]) + 0.7 * (a == 1) - 0.4 * (a == 2)
    frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"])
    frame["A"], frame["Y"] = a, y + rng.standard_normal(n)
    design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))
    result = CausalStudy(frame, design=design).identify(ATE(reference=0)).estimate(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        cross_fit=False,
        random_state=1,
    )
    for e in result.estimates:
        for v in ("auto", "doubly_robust", "plugin"):
            result.sensitivity.elements(estimand=e, nu2_estimator=v)
    result.assess()
else:
    from cleverly import AdaptiveTMLEMethod, CrossFitting, ModelSpec, TrialATE
    from cleverly import TrialWithExternalData

    rng = np.random.default_rng(0)
    s = rng.binomial(1, 0.5, n)
    w = rng.normal(size=n)
    a = np.where(s == 1, rng.binomial(1, 0.5, n), rng.binomial(1, 0.3, n))
    y = 1.0 + a + w + 0.5 * (1 - s) * (1 + a) + rng.normal(size=n)
    frame = pd.DataFrame({"Y": y, "A": a, "W": w, "S": s})
    method = AdaptiveTMLEMethod(
        form="pooled",
        models=ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression()),
        cross_fitting=CrossFitting(enabled=False, learner_folds=3),
    ).with_overrides(random_state=7)
    design = TrialWithExternalData(outcome="Y", treatment="A", adjustment=("W",), source="S")
    result = CausalStudy(frame, design=design).identify(TrialATE(population="trial")).estimate(
        method=method
    )
    result.assess()
entries = [dataclasses.asdict(e) for e in result.assessment_cache.info()]
print(json.dumps({"kind": kind, "n": n, "seconds": time.perf_counter() - start,
                  "total": sum(e["nbytes"] for e in entries), "entries": entries}))
