"""X154 routes for the audit harness: adaptive TMLE (trial with external data) and adaptive IPTW.

Name them in a cell spec as ``"../../rows/X154/probes/routes_x154.py:atmle"`` (relative to the
audit folder) or by absolute path.

``atmle`` options: ``population`` ("pooled" default, or "trial"), ``form`` ("cv" default, or
"pooled"), ``trial_share`` (0.5), ``external_treated`` (None keeps the law's A on external rows;
0.0 makes them controls only), ``n_folds`` (5, the method default), ``outcome`` binary or not is
read from the frame. ``working_basis`` "additive" passes ``WorkingBasis(interactions=False)``
(the alternative the memory guard names; the class is private, so it is imported from
``cleverly.estimators._working_basis``).

``adaptive_iptw`` options: ``estimand`` ("ate"), ``cross_fit`` (True), ``form`` ("targeted").
The reduced regression is the cell's regression learner unless ``reduced`` is "spline" (a
fixed-basis 1-D spline, the supported family).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from harness.routes import Context, Workload, _report, _runtime


def _source(frame: pd.DataFrame, share: float, seed: int) -> None:
    rng = np.random.default_rng(seed + 13)
    frame["S"] = (rng.uniform(size=len(frame)) < share).astype(int)


def atmle(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import AdaptiveTMLEMethod, CrossFitting, ModelSpec

    opts = ctx.options
    frame = ctx.frame
    _source(frame, float(opts.get("trial_share", 0.5)), ctx.random_state)
    if opts.get("external_treated") is not None:
        rng = np.random.default_rng(ctx.random_state + 17)
        ext = frame["S"] == 0
        frame.loc[ext, ctx.truth.design["treatment"]] = (
            rng.uniform(size=int(ext.sum())) < float(opts["external_treated"])).astype(int)
    y = frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    d = ctx.truth.design
    design = cleverly.TrialWithExternalData(outcome=d["outcome"], treatment=d["treatment"],
                                            adjustment=d["adjustment"], source="S")
    study = cleverly.CausalStudy(frame, design=design)
    effect = study.identify(cleverly.TrialATE(population=opts.get("population", "pooled")))
    extra: dict[str, Any] = {}
    if opts.get("working_basis") == "additive":
        from cleverly.estimators._working_basis import WorkingBasis
        extra["working_basis"] = WorkingBasis(interactions=False)
    method = AdaptiveTMLEMethod(
        models=ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                         treatment_learner=ctx.treatment_learner()),
        cross_fitting=CrossFitting(n_folds=int(opts.get("n_folds", 5))),
        form=opts.get("form", "cv"),
        **extra,
    ).with_overrides(random_state=ctx.random_state)
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=_report)




def adaptive_iptw(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import AdaptiveIPTWMethod, CrossFitting, ModelSpec

    opts = ctx.options
    d = ctx.truth.design
    design = cleverly.PointTreatment(**d)
    study = cleverly.CausalStudy(ctx.frame, design=design)
    est = {"ate": cleverly.ATE(), "rr": cleverly.RiskRatio(), "ey": cleverly.NaturalCourseMean()}
    effect = study.identify(est[opts.get("estimand", "ate")])
    reduced = ctx.learners["regression"]
    if opts.get("reduced") == "spline":
        from sklearn.linear_model import LinearRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import SplineTransformer
        reduced = make_pipeline(SplineTransformer(n_knots=5), LinearRegression())
    method = AdaptiveIPTWMethod(
        models=ModelSpec(treatment_learner=ctx.treatment_learner()),
        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
        reduced_outcome_learner=reduced,
        form=opts.get("form", "targeted"),
        runtime=_runtime(ctx),
    )
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=_report)
