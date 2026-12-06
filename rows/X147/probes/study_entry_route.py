"""X147 scale routes (audit plan section 4, C6): the study entry and ingestion.

``entry``: build the study in the chosen backend, identify, list the methods and preview the
fits. Nothing is fitted, so the learner time is zero and the cell's wall and peak above the data
are the library's ingestion cost. ``route_options``: ``backend`` (``pandas`` default, ``polars``,
``pyarrow``, ``arrow_pandas``), ``estimand`` (``ate``).

``point_backend``: the shared ``point_tmle`` route with the frame converted to ``backend`` first,
so a full fit's cost can be compared across backends.

The backend conversion runs in ``build``, outside the timed stages: it is the user's cost.
"""
from __future__ import annotations

from harness.routes import Context, Workload, point_tmle


def _convert(frame, backend):
    if backend in (None, "pandas"):
        return frame
    if backend == "polars":
        import polars as pl
        return pl.from_pandas(frame)
    if backend == "pyarrow":
        import pyarrow as pa
        return pa.Table.from_pandas(frame, preserve_index=False)
    if backend == "arrow_pandas":
        return frame.convert_dtypes(dtype_backend="pyarrow")
    raise ValueError(backend)


def entry(ctx: Context) -> Workload:
    import cleverly

    native = _convert(ctx.frame, ctx.options.get("backend"))
    design = cleverly.PointTreatment(**ctx.truth.design)
    kw = dict(outcome_learner=ctx.outcome_learner(True), treatment_learner=ctx.treatment_learner(),
              random_state=ctx.random_state)

    def fit():
        study = cleverly.CausalStudy(native, design=design)
        effect = study.identify(cleverly.ATE())
        effect.available_methods()
        effect.summary()
        return effect.planned_fits(**kw)

    return Workload(fit=fit)


def point_backend(ctx: Context) -> Workload:
    """Default point TMLE (ATE, cross-fitted) with the study built from a native frame."""
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod
    from harness.routes import _report, _runtime

    binary = set(ctx.frame[ctx.truth.design["outcome"]].dropna().unique()) <= {0, 1}
    native = _convert(ctx.frame, ctx.options.get("backend"))
    design = cleverly.PointTreatment(**ctx.truth.design)
    effect = cleverly.CausalStudy(native, design=design).identify(cleverly.ATE())
    method = TMLEMethod(models=ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                                         treatment_learner=ctx.treatment_learner()),
                        cross_fitting=CrossFitting(enabled=True), runtime=_runtime(ctx))
    return Workload(plan=lambda: effect.planned_fits(method),
                    fit=lambda: effect.estimate(method), report=_report)
