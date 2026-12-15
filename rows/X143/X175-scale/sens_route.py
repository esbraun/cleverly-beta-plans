"""X175 scale route: omitted-variable and simulated-confounding operations on a point TMLE fit.

The base fit runs once in the harness's ``build`` stage; each timed ``fit`` stage is one call
of the operation, so ``fits[k]`` reads the operation's own cost (and the learner calls of its
refits). ``route_options``:

- ``op``: ``bound`` (bounds at the default strengths, the robustness value and the default
  20 x 20 contour, through the module functions, which cache nothing), ``bound_plugin`` (the
  same with ``nu2_estimator="plugin"``; set ``plugin_lr`` for a qualifying treatment model),
  ``benchmark`` (one benchmark of ``k`` covariates: one refit), ``simulated`` (the 3 x 3 grid
  of the user guide, 8 refits, no calibration), ``calibration`` (the zero grid, no refit,
  with ``k`` benchmark covariates: the calibration alone).
- ``k``: covariates for ``benchmark`` and ``calibration`` (default 1), the first numeric ones.
- ``plugin_lr``: the treatment learner is a scikit-learn ``LogisticRegression(C=1)`` on the
  full design (the plug-in's qualifying model) instead of the cell's learner.
- ``cross_fit`` (default True).
"""

from __future__ import annotations

import types
from typing import Any

import pandas as pd

from harness.routes import Context, Workload, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting
    from cleverly.sensitivity import (ConfounderStrengthGrid, benchmark, contour_data,
                                      omitted_variable_bounds, robustness_value,
                                      simulated_confounding)

    opts = ctx.options
    op = opts.get("op", "bound")
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.ATE())
    treatment = ctx.treatment_learner()
    if opts.get("plugin_lr"):
        from sklearn.linear_model import LogisticRegression
        treatment = LogisticRegression(C=1.0, max_iter=2000)
    q_bounds = None if binary else (float(y.min()), float(y.max()))
    method = TMLEMethod(
        models=ModelSpec(outcome_learner=ctx.outcome_learner(binary), treatment_learner=treatment),
        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
        targeting=Targeting(q_bounds=q_bounds) if q_bounds else Targeting(),
        runtime=_runtime(ctx),
    )
    base = effect.estimate(method)
    numeric = [c for c in ctx.truth.design["adjustment"]
               if pd.api.types.is_numeric_dtype(ctx.frame[c]) and ctx.frame[c].nunique() > 2]
    names = tuple(numeric[: int(opts.get("k", 1))])
    seed = ctx.random_state

    if op == "bound":
        def run() -> Any:
            b = omitted_variable_bounds(base, "ate")
            rv = robustness_value(base, "ate")
            c = contour_data(base, "ate")
            return types.SimpleNamespace(bound=b, rv=rv, contour=c)
    elif op == "bound_plugin":
        def run() -> Any:
            b = omitted_variable_bounds(base, "ate", nu2_estimator="plugin")
            try:
                lim = (b.ci_lower, b.ci_upper)
            except Exception as exc:  # the limits may refuse (F26); the point bound is the cost
                lim = repr(exc)[:200]
            return types.SimpleNamespace(bound=b, limits=lim)
    elif op == "benchmark":
        def run() -> Any:
            return benchmark(base, names, estimand="ate", random_state=seed)
    elif op == "simulated":
        grid = ConfounderStrengthGrid(treatment=(0.0, 0.05, 0.10), outcome=(0.0, 0.25, 0.50))
        def run() -> Any:
            return simulated_confounding(base, "ate", grid=grid, random_state=seed)
    elif op == "calibration":
        grid = ConfounderStrengthGrid(treatment=(0.0,), outcome=(0.0,))
        def run() -> Any:
            return simulated_confounding(base, "ate", grid=grid, benchmark_covariates=names,
                                         random_state=seed)
    else:
        raise ValueError(f"unknown op {op!r}")

    def report(out: Any) -> Any:
        for item in vars(out).values() if isinstance(out, types.SimpleNamespace) else (out,):
            if hasattr(item, "summary"):
                str(item.summary())
        return None

    return Workload(fit=run, report=report)
