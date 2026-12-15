"""Point TMLE route for the X136 A4 calibration cells (harness of X145).

``route_options``: ``n_bootstrap`` (default 0) and ``cross_fit`` (default True). A frame with a
missing-outcome indicator (data ``missing_outcome``) also gets a missingness learner.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from harness.routes import Context, Workload, _report, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, Inference, ModelSpec, Targeting, TMLEMethod

    opts = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.ATE())
    extra: dict[str, Any] = {}
    if "missingness" in ctx.truth.design:
        extra["missingness_learner"] = ctx.treatment_learner()
    models = ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                       treatment_learner=ctx.treatment_learner(), **extra)
    method = TMLEMethod(models=models,
                        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
                        inference=Inference(n_bootstrap=int(opts.get("n_bootstrap", 0))),
                        targeting=Targeting(), runtime=_runtime(ctx))
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=_report)
