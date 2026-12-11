"""X179 scale route: ``result.diagnostics.learners()`` on a point TMLE fit, through the X145 harness.

The base fit runs once in the harness's ``build`` stage; each timed ``fit`` stage is one
``learners()`` call, so ``fits[k]`` reads the assessment's own cost. The ``plan`` stage is
``learners(plan_only=True)``, whose text lists each check's planned refits.
``route_options``: ``checks`` (list, default None: the default checks), ``alternatives``
("glm" for ``{"glm": GLM()}``, default None: the library's default swap set), ``cross_fit`` (True).
"""

from __future__ import annotations

import types
from typing import Any

import pandas as pd

from harness.routes import Context, Workload, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.learners import GLM
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod

    opts = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.ATE())
    method = TMLEMethod(
        models=ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                         treatment_learner=ctx.treatment_learner()),
        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
        runtime=_runtime(ctx),
    )
    base = effect.estimate(method)
    call: dict[str, Any] = dict(random_state=ctx.random_state)
    if opts.get("checks") is not None:
        call["checks"] = tuple(opts["checks"])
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

    return Workload(plan=plan, fit=lambda: base.diagnostics.learners(**call), report=report)
