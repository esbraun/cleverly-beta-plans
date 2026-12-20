"""Check native stderr between stage markers. Run separately for each policy."""
import json
import resource
import sys

limit = 8 * 2**30
resource.setrlimit(resource.RLIMIT_AS, (limit, limit))

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import CausalStudy, ModifiedTreatmentPolicy, PointTreatment
from cleverly.interventions import Shift
from cleverly.learners import GLM


def mark(stage):
    print(f"--- {stage} ---", file=sys.stderr, flush=True)


def record(stage, **fields):
    print(json.dumps(dict(stage=stage, **fields)), flush=True)


def main(cell):
    if cell not in ("uncapped", "capped") or sys.warnoptions:
        raise ValueError("Expected a named arm and Python's ordinary warning policy")
    # X179 p01, _law.draw. Keep the same random stream, including uniforms for Y.
    n = 500
    rng = np.random.default_rng(21)
    w1, w2 = rng.standard_normal(n), rng.standard_normal(n)
    a = 0.5 * w1 - 0.3 * w2 + rng.standard_normal(n)
    eta = -0.2 + 0.4 * a + 0.5 * w1 - 0.4 * w2
    y = (rng.uniform(size=n) < 1.0 / (1.0 + np.exp(-eta))).astype(float)
    frame = pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y})
    cap = None if cell == "uncapped" else 1.0
    above = int(np.sum(a + 0.5 > a.max()))
    record("start", cell=cell, n=n, cap=cap, uncapped_above=above,
           largest=float(a.max()), warnoptions=sys.warnoptions)
    if above != 2 or a.max() <= 1.5:
        raise ValueError("The original extrapolation witness changed")

    study = CausalStudy(frame, design=PointTreatment(
        outcome="Y", treatment="A", adjustment=["W1", "W2"], treatment_kind="continuous"
    ))
    mark("fit")
    result = study.estimate(
        ModifiedTreatmentPolicy([Shift(0.5, cap=cap), Shift(0.5, cap=1.5, name="capped")]),
        outcome_learner=LogisticRegression(C=1e6, max_iter=2000),
        treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
        random_state=2,
    )
    recorded = getattr(result, "fit_warnings", None)
    record("fit", warnings=None if recorded is None else [
        (w.category, w.message, w.count) for w in recorded
    ])

    # Explicit alternative keeps the default Super Learner out of both plan and run.
    alternatives = {"glm": {"outcome": GLM(), "treatment": LogisticRegression(max_iter=1000)}}
    mark("plan")
    plan = result.diagnostics.learners(
        checks=("drift", "swaps"), alternatives=alternatives, plan_only=True, random_state=0
    )
    preview = {c.name: (c.status, c.refits, c.reading) for c in plan.checks}
    record("plan", checks=preview)
    if preview["swaps"][:2] != ("planned", 6) or preview["drift"][:2] != ("planned", 80):
        raise ValueError("Unexpected refit plan")

    for name in ("calibration", "drift", "swaps"):
        mark(name)
        options = {"alternatives": alternatives} if name == "swaps" else {}
        report = result.diagnostics.learners(checks=(name,), random_state=0, **options)
        check, = (c for c in report.checks if c.name == name)
        record(name, status=check.status, refits=check.refits, reading=check.reading,
               detail=check.detail)
    mark("end")


if __name__ == "__main__":
    main(*sys.argv[1:])
