"""X179 scale route: ``learners()`` on an LTMLE fit (harness ``longitudinal`` family).

The LTMLE fit (X163's study-API path: always against never, the cell's learners) runs once in
the build stage; each timed fit stage is one ``learners()`` call. ``route_options``: ``checks``
(list, default ["history"]), ``alternatives`` ("glm" for ``{"glm": GLM()}``).
"""

from __future__ import annotations

import types
from typing import Any

import pandas as pd

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.learners import GLM

    opts = ctx.options
    design = dict(ctx.truth.design)
    nodes = len(design["treatment"])
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.LongitudinalTreatment(**design))
    estimand = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
    base = study.estimate(
        estimand,
        outcome_learner=ctx.outcome_learner(binary=True),
        pseudo_learner=ctx.learner_for(False),
        treatment_learner=ctx.treatment_learner(),
        censoring_learner=ctx.learner_for(True),
        random_state=ctx.random_state,
        n_jobs=ctx.n_jobs,
    )
    call: dict[str, Any] = dict(random_state=ctx.random_state,
                                checks=tuple(opts.get("checks", ("history",))))
    if opts.get("alternatives") == "glm":
        call["alternatives"] = {"glm": GLM()}

    def plan() -> Any:
        planned = base.diagnostics.learners(plan_only=True, **call)
        text = "; ".join(f"{c.name}: {c.refits} refits ({c.reading[:160]})" for c in planned.checks)
        return types.SimpleNamespace(total_fits=None, total_candidate_fits=None, exact=None,
                                     min_fits=None, folds=None, text=text)

    def report(r: Any) -> Any:
        str(r.summary())
        return r.to_frame()

    baseline = ctx.frame[list(design["baseline"])]
    width = pd.get_dummies(baseline, drop_first=True).shape[1]
    history = width + sum(len(block) for block in design.get("time_varying", ())) + nodes
    return Workload(plan=plan, fit=lambda: base.diagnostics.learners(**call), report=report,
                    design_bytes=8 * len(ctx.frame) * (history + 1))
