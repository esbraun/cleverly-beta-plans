"""X158 scale routes (C6): the dose-response curve and the continuous-dose MSM, through the study API.

Named in a cell spec as ``"../../rows/X142/X158-scale/dose_routes.py:curve"`` or ``...:msm``,
with data ``{"family": "point", "treatment": "continuous", "outcome": "binary", ...}``.

``curve``: ``DoseResponseCurve`` of a ``DoseResponse`` with doses at the treatment's 10th, 25th,
50th, 75th and 90th percentiles and bandwidths 0.5 and 1.0 times its standard deviation (10 pairs),
support the 1st to 99th percentiles.  ``msm``: ``MSMProjection(MSM.linear(doses=(q10, q90)))``.
The declaration reads the sample's quantiles only to place itself on the generator's scale; a scale
cell measures cost, not a declared estimand.

``route_options``: ``density_bins`` (int; ``None`` is the default grid), ``plot`` (true runs
``result.plot()`` in the plot stage), ``band`` (int: ``n_multiplier`` draws on the curve route).
"""

from __future__ import annotations

from typing import Any

import numpy as np

from harness.routes import Context, Workload, _plot, _report, _runtime


def _dose(ctx: Context) -> np.ndarray:
    return np.asarray(ctx.frame[ctx.truth.design["treatment"]], dtype=float)


def _method(ctx: Context) -> Any:
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod

    spec: dict[str, Any] = {"outcome_learner": ctx.outcome_learner(True),
                            "treatment_learner": ctx.treatment_learner()}
    if ctx.options.get("density_bins"):
        spec["density_bins"] = int(ctx.options["density_bins"])
    extra: dict[str, Any] = {}
    if ctx.options.get("band"):
        extra["n_multiplier"] = int(ctx.options["band"])
    return TMLEMethod(models=ModelSpec(**spec), cross_fitting=CrossFitting(),
                      runtime=_runtime(ctx), **extra)


def curve(ctx: Context) -> Workload:
    import cleverly
    from cleverly.dose_response import DoseResponse

    a = _dose(ctx)
    q = np.quantile(a, [0.01, 0.10, 0.25, 0.50, 0.75, 0.90, 0.99])
    sd = float(a.std())
    declaration = DoseResponse(doses=tuple(float(x) for x in q[1:6]),
                               bandwidths=(0.5 * sd, 1.0 * sd),
                               support=(float(q[0]), float(q[6])))
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.DoseResponseCurve(declaration))
    method = _method(ctx)
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=_report, plot=_plot if ctx.options.get("plot") else None)


def msm(ctx: Context) -> Workload:
    import cleverly
    from cleverly.msm import MSM

    a = _dose(ctx)
    lo, hi = (float(x) for x in np.quantile(a, [0.10, 0.90]))
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.MSMProjection(MSM.linear(doses=(lo, hi))))
    method = _method(ctx)
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=_report, plot=_plot if ctx.options.get("plot") else None)


def curve_direct(ctx: Context) -> Workload:
    """The same declaration as ``curve``, fitted with ``DoseResponseTMLE`` directly, which takes
    ``max_memory_bytes`` (the study route refuses it). ``n_folds`` 10 as the study route."""
    from cleverly.dose_response import DoseResponse
    from cleverly.estimators import DoseResponseTMLE

    a = _dose(ctx)
    q = np.quantile(a, [0.01, 0.10, 0.25, 0.50, 0.75, 0.90, 0.99])
    sd = float(a.std())
    declaration = DoseResponse(doses=tuple(float(x) for x in q[1:6]),
                               bandwidths=(0.5 * sd, 1.0 * sd),
                               support=(float(q[0]), float(q[6])))
    design = ctx.truth.design
    kwargs: dict[str, Any] = {"outcome_learner": ctx.outcome_learner(True),
                              "treatment_learner": ctx.treatment_learner(), "n_folds": 10,
                              "random_state": ctx.random_state, "n_jobs": ctx.n_jobs,
                              "max_memory_bytes": ctx.max_memory_bytes}
    if ctx.options.get("density_bins"):
        kwargs["density_bins"] = int(ctx.options["density_bins"])
    est = DoseResponseTMLE(declaration, **kwargs)
    fit_args = {"outcome": design["outcome"], "treatment": design["treatment"],
                "covariates": list(design["adjustment"])}
    return Workload(plan=lambda: None, fit=lambda: est.fit(ctx.frame, **fit_args),
                    report=_report, plot=None)
