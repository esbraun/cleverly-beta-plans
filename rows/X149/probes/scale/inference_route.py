"""X149 scale route: point TMLE through the study API with the inference settings of the cell.

``route_options``: ``estimand`` ("ate" or "ey": every arm's mean), ``cross_fit`` (default
False), ``n_bootstrap`` (0), ``simultaneous`` (None: the engine default), ``n_multiplier``
(10,000).
"""

from __future__ import annotations

import pandas as pd
from harness.routes import Context, Workload, _report, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, Inference, ModelSpec, Targeting, TMLEMethod

    opts = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    estimand = cleverly.CounterfactualMean() if opts.get("estimand") == "ey" else cleverly.ATE()
    effect = study.identify(estimand)
    method = TMLEMethod(
        models=ModelSpec(outcome_learner=ctx.outcome_learner(binary), treatment_learner=ctx.treatment_learner()),
        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", False))),
        targeting=Targeting(),
        inference=Inference(
            n_bootstrap=int(opts.get("n_bootstrap", 0)),
            simultaneous=opts.get("simultaneous"),
            n_multiplier=int(opts.get("n_multiplier", 10_000)),
        ),
        runtime=_runtime(ctx),
    )
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method), report=_report)
