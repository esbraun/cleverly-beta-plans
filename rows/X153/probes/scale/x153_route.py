"""X153 scale route: collaborative TMLE and DR-TMLE through the study API.

``route_options``: ``method`` (``ctmle`` or ``drtmle``), ``strategy`` (C-TMLE, default greedy),
``patience``, ``selection_folds``, ``cross_fit`` (default True), ``estimand`` (default ate),
``reduced_crossfit`` (DR-TMLE, default foldwise), ``treatment_adjustment`` (first k numeric
covariates when an int). The cell's learners fill every slot (the DR-TMLE reduced slots fall back
to them: a classifier for the reduced probability, a regressor for the two regressions).
"""

from __future__ import annotations

import pandas as pd

from harness.routes import Context, Workload, _estimand, _report, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, Targeting

    opts = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    design = dict(ctx.truth.design)
    k = opts.get("treatment_adjustment")
    if isinstance(k, int):
        numeric = [c for c in design["adjustment"] if pd.api.types.is_numeric_dtype(ctx.frame[c])]
        design["treatment_adjustment"] = tuple(numeric[:k])
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**design))
    effect = study.identify(_estimand(opts.get("estimand", "ate")))
    models = ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                       treatment_learner=ctx.treatment_learner())
    q_bounds = None if binary else (float(y.min()), float(y.max()))
    targeting = Targeting(q_bounds=q_bounds) if q_bounds else Targeting()
    common = dict(models=models, cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
                  targeting=targeting, runtime=_runtime(ctx))
    if opts.get("method", "ctmle") == "ctmle":
        extra = {key: opts[key] for key in ("strategy", "patience", "selection_folds", "preorder") if key in opts}
        method = cleverly.CollaborativeTMLEMethod(**common, **extra)
    else:
        extra = {}
        if "reduced_crossfit" in opts:
            extra["reduced_crossfit"] = opts["reduced_crossfit"]
        extra["reduced_outcome_learner"] = ctx.learner_for(False)
        extra["reduced_mechanism_residual_learner"] = ctx.learner_for(False)
        extra["reduced_treatment_learner"] = ctx.learner_for(True)
        method = cleverly.DRTMLEMethod(**common, **extra)
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=_report)
