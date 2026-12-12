"""X157 scale route: longitudinal IPSI through the study API, default settings (10 folds).

``CausalStudy(frame, design=LongitudinalTreatment(...)).estimate(IncrementalEffect([1, 2, 0.5]), method="ipsi", **learners)``.
Learners: treatment ``ctx.treatment_learner()``, outcome ``ctx.outcome_learner(binary=True)``,
pseudo ``ctx.learner_for(False)``, censoring ``ctx.learner_for(True)``.
``route_options``: ``tilts`` (default 3), ``n_folds``, ``cross_fit``, ``plot``, ``support``.
"""
from __future__ import annotations
from typing import Any
import pandas as pd
from harness.routes import Context, Workload, _plot

def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.interventions import Incremental
    opts = ctx.options
    deltas = [1.0, 2.0, 0.5, 1.5, 3.0, 0.75][: int(opts.get("tilts", 3))]
    design = dict(ctx.truth.design)
    nodes = len(design["treatment"])
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.LongitudinalTreatment(**design))
    estimand = cleverly.IncrementalEffect([Incremental(d) for d in deltas])
    kw: dict[str, Any] = dict(treatment_learner=ctx.treatment_learner(), outcome_learner=ctx.outcome_learner(binary=True),
                              pseudo_learner=ctx.learner_for(False), censoring_learner=ctx.learner_for(True),
                              random_state=ctx.random_state, n_jobs=ctx.n_jobs)
    for key in ("n_folds", "cross_fit"):
        if key in opts:
            kw[key] = opts[key]
    if ctx.max_memory_bytes is not None:
        kw["max_memory_bytes"] = ctx.max_memory_bytes

    def report(result: Any) -> Any:
        str(result.summary())
        if opts.get("support"):
            result.diagnostics.support().to_frame()
        return result.to_frame()

    baseline = ctx.frame[list(design["baseline"])]
    width = pd.get_dummies(baseline, drop_first=True).shape[1]
    history = width + sum(len(b) for b in design.get("time_varying", ())) + nodes
    return Workload(plan=lambda: study.planned_fits(estimand, method="ipsi", **kw),
                    fit=lambda: study.estimate(estimand, method="ipsi", **kw), report=report,
                    plot=_plot if opts.get("plot") else None, design_bytes=8 * len(ctx.frame) * (history + 1))
