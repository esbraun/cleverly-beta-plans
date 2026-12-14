"""X155 harness route: point riesz_tmle through the study API (plan section 4 cells).

``route_options``: ``estimand`` ("ate" default; "rr", "or", "mean1"), ``representer``
("direct" default, "analytic"), ``dictionary`` ("default"; "linear": a fixed ``Linear`` basis on
the continuous covariates, the only direct dictionary that fits at p = 100; its interval is
withheld), ``plot`` (False).
Use as ``"route": "../../rows/X155/probes/route_riesz.py:riesz"`` from the audit folder.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

from harness.routes import Context, Workload, _plot, _report


def riesz(ctx: Context) -> Workload:
    import cleverly
    from cleverly.bases import Linear
    from cleverly.methods import RieszTMLEMethod
    from cleverly.riesz import AnalyticRepresenter, DirectRiesz

    opts = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    estimand = {"ate": cleverly.ATE(), "rr": cleverly.RiskRatio(), "or": cleverly.OddsRatio(),
                "mean1": cleverly.CounterfactualMean(1)}[opts.get("estimand", "ate")]
    effect = study.identify(estimand)
    kw: dict[str, Any] = {"outcome_learner": ctx.outcome_learner(binary),
                          "random_state": ctx.random_state, "n_jobs": ctx.n_jobs}
    if opts.get("representer", "direct") == "analytic":
        kw["representer"] = AnalyticRepresenter()
        kw["treatment_learner"] = ctx.treatment_learner()
    elif opts.get("dictionary", "default") == "linear":
        cont = [c for c in ctx.frame.columns if c.startswith("x")]
        kw["representer"] = DirectRiesz(dictionary=Linear(cont))
    method = RieszTMLEMethod().with_overrides(**kw)
    return Workload(
        plan=lambda: effect.planned_fits(method),
        fit=lambda: effect.estimate(method),
        report=_report,
        plot=_plot if opts.get("plot") else None,
    )
