"""X169 harness route: collaborative TMLE of a risk curve (SurvivalCTMLE) through the study API.

``route_options``:
- ``horizons``: ``"default"`` (no ``horizons=``, the library default: every grid time), ``"all"``
  (every grid time, named), or ``"checkpoints"`` (5, 10, 15, 20).
- ``pooled``: ``hazard_pooling="pooled"`` when true (the G50 configuration).
- ``cross_fit``: default True (the study default, 10 outer folds for the initial hazard).
- ``estimand``: ``"contrast"`` (default) or ``"mean"``.
- ``model``: ``"ctmle"`` (default) or ``"drtmle"`` (``SurvivalDRTMLE``, for the sibling cells).

Data family ``discrete_survival`` (20 intervals) with ``categorical="codes"``: longitudinal
containers refuse string columns (X163-F1).
"""

from __future__ import annotations

from typing import Any

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CollaborativeTMLEMethod, DRTMLEMethod

    opts = ctx.options
    intervals = int(ctx.frame["T"].max())
    grid = tuple(range(1, intervals + 1))
    design = cleverly.TimeToEvent(
        time="T", event="E", treatment="A", baseline=tuple(ctx.truth.design["baseline"]), grid=grid
    )
    which = opts.get("horizons", "default")
    hz: dict[str, Any] = {}
    if which == "all":
        hz["horizons"] = grid
    elif which == "checkpoints":
        hz["horizons"] = tuple(h for h in (5, 10, 15, 20) if h <= intervals)
    regimens = {"arm1": 1, "arm0": 0}
    if opts.get("estimand", "contrast") == "mean":
        estimand = cleverly.RegimeMean(regimens, **hz)
    else:
        estimand = cleverly.RegimeContrast(regimens, reference="arm0", **hz)
    kw: dict[str, Any] = dict(
        outcome_learner=ctx.outcome_learner(binary=True),
        cross_fit=bool(opts.get("cross_fit", True)),
        random_state=ctx.random_state,
        n_jobs=ctx.n_jobs,
    )
    if opts.get("model", "ctmle") == "drtmle":
        kw.update(method=DRTMLEMethod(), treatment_learner=ctx.treatment_learner(),
                  censoring_learner=ctx.learner_for(binary=True))
    else:
        kw["method"] = CollaborativeTMLEMethod()
    if ctx.max_memory_bytes is not None:
        kw["max_memory_bytes"] = ctx.max_memory_bytes
    if opts.get("pooled"):
        kw["hazard_pooling"] = "pooled"
    study = cleverly.CausalStudy(ctx.frame, design=design)

    def report(result: Any) -> Any:
        str(result.summary())
        return result.to_frame()

    return Workload(
        plan=lambda: study.planned_fits(estimand, **kw),
        fit=lambda: study.estimate(estimand, **kw),
        report=report,
    )
