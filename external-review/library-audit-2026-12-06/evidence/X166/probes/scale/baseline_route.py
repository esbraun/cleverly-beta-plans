"""X166 scale route: the three longitudinal baselines through the study API.

``CausalStudy(frame, design=LongitudinalTreatment(...)).estimate(RegimeContrast({"always": 1,
"never": 0}, reference="never"), method=<method>, **learners)``.

``route_options``:
- ``method``: ``"gcomp"``, ``"ipw"`` or ``"parametric_gformula"``.
- ``learners``: ``"glm"`` (the method's default: every learner left at None, a main-terms GLM)
  or ``"cell"`` (the cell's L0/L1 on every model the method reads that takes one: gcomp's
  outcome and pseudo-outcome, ipw's treatment and censoring, the g-formula's outcome; the
  g-formula's Gaussian covariate models must be GLM and stay at None).
- ``n_draws`` (g-formula), ``plot``, ``support``.
The g-formula declares every time-varying column ``"normal"`` (the law's L are Gaussian).
"""
from __future__ import annotations

from typing import Any

import pandas as pd
from harness.routes import Context, Workload, _plot


def build(ctx: Context) -> Workload:
    import cleverly

    opts = ctx.options
    method = opts.get("method", "gcomp")
    design = dict(ctx.truth.design)
    nodes = len(design["treatment"])
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.LongitudinalTreatment(**design))
    estimand = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
    kw: dict[str, Any] = dict(random_state=ctx.random_state, n_jobs=ctx.n_jobs)
    cell = opts.get("learners", "glm") == "cell"
    if method == "gcomp" and cell:
        kw.update(outcome_learner=ctx.outcome_learner(binary=True), pseudo_learner=ctx.learner_for(False))
    elif method == "ipw" and cell:
        kw.update(treatment_learner=ctx.treatment_learner(), censoring_learner=ctx.learner_for(True))
    elif method == "parametric_gformula":
        own = {"covariate_types": {c: "normal" for block in design["time_varying"] for c in block}}
        if "n_draws" in opts:
            own["n_draws"] = int(opts["n_draws"])
        # The method's own settings ride on the method object: the string form refuses them.
        method = cleverly.ParametricGFormulaMethod(**own)
        if cell:
            kw["outcome_learner"] = ctx.outcome_learner(binary=True)

    def report(result: Any) -> Any:
        str(result.summary())
        if opts.get("support"):
            result.diagnostics.support().to_frame()
        return result.to_frame()

    baseline = ctx.frame[list(design["baseline"])]
    width = pd.get_dummies(baseline, drop_first=True).shape[1]
    history = width + sum(len(b) for b in design.get("time_varying", ())) + nodes
    return Workload(
        plan=lambda: study.planned_fits(estimand, method=method, **kw),
        fit=lambda: study.estimate(estimand, method=method, **kw),
        report=report,
        plot=_plot if opts.get("plot") else None,
        design_bytes=8 * len(ctx.frame) * (history + 1),
    )
