"""X161 scale route (C6): a learned-rule value through the study API.

Named in a cell spec as ``"../../rows/X161/probes/rule_routes.py:build"``, with data
``{"family": "point", "outcome": "binary", ...}`` (binary treatment). ``route_options``:

- ``estimand``: ``"value"`` (``LearnedRuleValue``, default), ``"optimal"``
  (``OptimalRuleValue``) or ``"contrast"`` (``LearnedRuleContrast(against=(Static(1),))``).
- ``loss``: ``"plug_in"`` (default), ``"blip"`` or ``"weighted_classification"`` (the rule learner
  is the cell's regression or classification learner), or ``"ep"`` (default sieve over the
  first ``ep_modifiers`` continuous covariates, default 2).
- ``fold_evaluation``: false (the default ``CrossFitting()``, the stacked report) or true.
- ``cross_fit``: true (default) or false (the in-sample fit).
- ``plot``: run ``result.plot()`` in the plot stage.
"""

from __future__ import annotations

from typing import Any

from harness.routes import Context, Workload, _plot, _report, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.interventions import LearnedRule, Static
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod

    opts = ctx.options
    design = cleverly.PointTreatment(**ctx.truth.design)
    study = cleverly.CausalStudy(ctx.frame, design=design)
    loss = opts.get("loss", "plug_in")
    if loss == "plug_in":
        rule = LearnedRule()
    elif loss == "blip":
        rule = LearnedRule(loss="blip", learner=ctx.learner_for(False))
    elif loss == "weighted_classification":
        rule = LearnedRule(loss=loss, learner=ctx.learner_for(True))
    elif loss == "ep":
        from cleverly.bases import Modifiers

        cols = [c for c in ctx.truth.design["adjustment"] if ctx.frame[c].dtype.kind == "f"]
        cols = cols[: int(opts.get("ep_modifiers", 2))]
        pad = {c: (float(ctx.frame[c].min()) - 1.0, float(ctx.frame[c].max()) + 1.0) for c in cols}
        rule = LearnedRule(loss="ep", modifiers=Modifiers(cols, domains=pad))
    else:
        raise ValueError(loss)
    kind = opts.get("estimand", "value")
    if kind == "value":
        estimand = cleverly.LearnedRuleValue(rule=rule)
    elif kind == "optimal":
        estimand = cleverly.OptimalRuleValue(rule=rule)
    else:
        estimand = cleverly.LearnedRuleContrast(against=(Static(1),), rule=rule)
    effect = study.identify(estimand)
    if opts.get("cross_fit", True):
        cf = CrossFitting(fold_evaluation=bool(opts.get("fold_evaluation", False)))
    else:
        cf = CrossFitting(enabled=False)
    method = TMLEMethod(
        models=ModelSpec(outcome_learner=ctx.outcome_learner(True),
                         treatment_learner=ctx.treatment_learner()),
        cross_fitting=cf, runtime=_runtime(ctx))
    return Workload(
        plan=lambda: effect.planned_fits(method),
        fit=lambda: effect.estimate(method),
        report=_report,
        plot=_plot if opts.get("plot") else None,
    )
