"""X176 scale route: one X176 sensitivity call on a point TMLE fit, through the X145 harness.

The base fit runs once in the harness's ``build`` stage; each timed ``fit`` stage is one call
of the free function (uncached) for ``route_options["op"]``: ``tipping`` (``tipping_gamma(estimand="ate")``), ``tilt``
(``missingness_tilt`` on the default grid), ``evalue``, ``marginal`` (``marginal_bounds`` with
``route_options["gamma"]``, default the library's grid), or ``fit`` (the point fit itself, the
per-call reference). The fit uses the cell's learners; a law with ``missing_outcome`` gets the
cell's classifier as its missingness learner. Continuous outcomes declare the observed range.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from harness.routes import Context, Workload, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting

    opts = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.ATE())
    roles = dict(outcome_learner=ctx.outcome_learner(binary), treatment_learner=ctx.treatment_learner())
    if "missingness" in ctx.truth.design:
        roles["missingness_learner"] = ctx.learner_for(binary=True)
    targeting = Targeting() if binary else Targeting(q_bounds=(float(y.min()), float(y.max())))
    method = TMLEMethod(models=ModelSpec(**roles), cross_fitting=CrossFitting(),
                        targeting=targeting, runtime=_runtime(ctx))
    op = opts.get("op", "tipping")
    if op == "fit":
        return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                        report=lambda r: r.summary())
    base = effect.estimate(method)
    from cleverly import sensitivity as sens

    # The free functions, not the facade: the facade caches each call on the result, so its warm
    # repeats would time a cache hit.
    calls = {
        "tipping": lambda: sens.tipping_gamma(base, "ate"),
        "tilt": lambda: sens.missingness_tilt(base, estimands=["ate"]),
        "evalue": lambda: sens.evalue(base),
        "marginal": lambda: sens.marginal_sensitivity_bounds(
            base, **({"gamma": tuple(opts["gamma"])} if "gamma" in opts else {})),
    }
    return Workload(plan=None, fit=calls[op], report=lambda r: repr(r))
