"""X157 scale route: point incremental TMLE through the study API, default settings.

``CausalStudy(frame, design=PointTreatment(...)).estimate(IncrementalEffect([1, 2, 0.5]), **learners)``.
``route_options``: ``tilts`` (default 3: natural course, x2, x0.5; more adds x1.5, x3, ...),
``mean`` (IncrementalMean instead of the effect), ``plot``, ``support`` (time diagnostics.support()).
"""
from __future__ import annotations
from typing import Any
import pandas as pd
from harness.routes import Context, Workload, _plot

EXTRA = (1.5, 3.0, 0.75, 4.0, 0.25, 6.0, 0.125)

def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.interventions import Incremental
    opts = ctx.options
    k = int(opts.get("tilts", 3))
    deltas = [1.0, 2.0, 0.5, *EXTRA][:k]
    tilts = [Incremental(d) for d in deltas]
    estimand = (cleverly.IncrementalMean if opts.get("mean") else cleverly.IncrementalEffect)(tilts)
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    kw: dict[str, Any] = dict(outcome_learner=ctx.outcome_learner(binary), treatment_learner=ctx.treatment_learner(),
                              random_state=ctx.random_state, n_jobs=ctx.n_jobs)
    if ctx.max_memory_bytes is not None:
        kw["max_memory_bytes"] = ctx.max_memory_bytes
    effect = study.identify(estimand)

    def report(result: Any) -> Any:
        str(result.summary())
        if opts.get("support"):
            str(result.diagnostics.support())
        return result.to_frame()

    return Workload(plan=lambda: effect.planned_fits(**kw), fit=lambda: effect.estimate(**kw), report=report,
                    plot=_plot if opts.get("plot") else None)
