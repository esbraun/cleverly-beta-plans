"""X156 scale route (C6): a point modified treatment policy through the study API.

Named in a cell spec as ``"../../rows/X142/X156-scale/mtp_routes.py:build"``, with data
``{"family": "point", "treatment": "continuous", ...}``. ``route_options``:

- ``ratio``: ``None`` (the default, which resolves to the classifier route), ``"classifier"`` or
  ``"density"``.
- ``density_bins``: an int, or ``None`` for the default grid on the density route.
- ``effect``: true for ``ModifiedTreatmentPolicyEffect`` of (natural course, +0.5) instead of the
  mean under +0.5 alone (``ModifiedTreatmentPolicy``).
- ``plot``: run ``result.plot()`` in the plot stage.

The outcome is binary; the treatment learner is the cell's ``treatment`` learner (a classifier:
the stacked classification on the classifier route, the pooled hazard on the density route).
"""

from __future__ import annotations

from typing import Any

from harness.routes import Context, Workload, _plot, _report, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.interventions import Shift
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod

    opts = ctx.options
    design = cleverly.PointTreatment(**ctx.truth.design)
    study = cleverly.CausalStudy(ctx.frame, design=design)
    if opts.get("effect"):
        estimand = cleverly.ModifiedTreatmentPolicyEffect([Shift(0.0, cap=None), Shift(0.5, cap=None)])
    else:
        estimand = cleverly.ModifiedTreatmentPolicy([Shift(0.5, cap=None)])
    effect = study.identify(estimand)
    spec: dict[str, Any] = {"outcome_learner": ctx.outcome_learner(True),
                            "treatment_learner": ctx.treatment_learner()}
    if opts.get("ratio"):
        spec["ratio"] = opts["ratio"]
    if opts.get("density_bins"):
        spec["density_bins"] = int(opts["density_bins"])
    method = cleverly.TMLEMethod(models=ModelSpec(**spec), cross_fitting=CrossFitting(),
                                 runtime=_runtime(ctx))
    return Workload(
        plan=lambda: effect.planned_fits(method),
        fit=lambda: effect.estimate(method),
        report=_report,
        plot=_plot if opts.get("plot") else None,
    )
