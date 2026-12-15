"""X168 harness route: point-treatment discrete-time survival through the study API.

``route_options``:
- ``model``: ``"iterated_mean"`` (default, the library default), ``"hazard"`` (one-step targeting) or
  ``"drtmle"`` (``SurvivalDRTMLE`` through ``method=DRTMLEMethod()``).
- ``horizons``: ``"checkpoints"`` (default, 5, 10, 15, 20) or ``"all"`` (every grid time).
- ``estimand``: ``"contrast"`` (default) or ``"mean"``.
- ``pooled``: ``hazard_pooling="pooled"`` when true.
- ``cross_fit``: default True (the library default).
- ``rmst``: also compute ``rmst("arm1", 20, versus="arm0")`` in the report (needs ``"mean"``).

The data family is ``discrete_survival`` (20 intervals); covariates must be numeric
(``categorical="codes"``), because longitudinal containers refuse string columns (X163-F1).
"""

from __future__ import annotations

from typing import Any

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import cleverly

    opts = ctx.options
    intervals = int(ctx.frame["T"].max())
    grid = tuple(range(1, intervals + 1))
    design = cleverly.TimeToEvent(
        time="T", event="E", treatment="A", baseline=tuple(ctx.truth.design["baseline"]), grid=grid
    )
    horizons = grid if opts.get("horizons") == "all" else tuple(h for h in (5, 10, 15, 20) if h <= intervals)
    regimens = {"arm1": 1, "arm0": 0}
    if opts.get("estimand", "contrast") == "mean":
        estimand = cleverly.RegimeMean(regimens, horizons=horizons)
    else:
        estimand = cleverly.RegimeContrast(regimens, reference="arm0", horizons=horizons)
    kw: dict[str, Any] = dict(
        treatment_learner=ctx.treatment_learner(),
        censoring_learner=ctx.learner_for(binary=True),
        cross_fit=bool(opts.get("cross_fit", True)),
        random_state=ctx.random_state,
        n_jobs=ctx.n_jobs,
    )
    if ctx.max_memory_bytes is not None:
        kw["max_memory_bytes"] = ctx.max_memory_bytes
    if opts.get("model") == "drtmle":
        from cleverly.methods import DRTMLEMethod

        kw.update(outcome_learner=ctx.outcome_learner(binary=True), method=DRTMLEMethod())
    elif opts.get("model", "iterated_mean") == "hazard":
        kw.update(outcome_learner=ctx.outcome_learner(binary=True), survival_model="hazard",
                  targeting="one_step")
    else:
        kw.update(outcome_learner=ctx.outcome_learner(binary=True),
                  pseudo_learner=ctx.learner_for(binary=False))
    if opts.get("pooled"):
        kw["hazard_pooling"] = "pooled"
    study = cleverly.CausalStudy(ctx.frame, design=design)

    def report(result: Any) -> Any:
        str(result.summary())
        frame = result.curve()
        if opts.get("rmst"):
            result.rmst("arm1", intervals, versus="arm0")
        return frame

    return Workload(
        plan=lambda: study.planned_fits(estimand, **kw),
        fit=lambda: study.estimate(estimand, **kw),
        report=report,
    )
