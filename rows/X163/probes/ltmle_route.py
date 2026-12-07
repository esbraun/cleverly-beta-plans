"""X163 scale route: LTMLE at the end of study through the study API, default settings.

``CausalStudy(frame, design=LongitudinalTreatment(...)).estimate(RegimeContrast(...), **learners)``,
the path a user takes, with the cell's learners and every other setting at its default
(``n_folds``, ``g_bounds``, targeting).  ``planned_fits`` is the study's own preview.

``route_options``:
- ``regimens``: number of static regimens (default 2: always and never; above 2 adds plans
  that switch on at node k, the regimen-count stress).
- ``n_folds``, ``repeats``: passed through when given.
- ``assess``: also time ``assess().summary()`` in the report stage.
- ``plot``: draw ``result.plot()``.

Learners: outcome ``ctx.outcome_learner(binary=True)``; the pseudo-outcome regression
``ctx.learner_for(False)`` (a classifier cannot regress the pseudo-outcome, X163-F7); treatment
``ctx.treatment_learner()``; censoring ``ctx.learner_for(True)``.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from harness.routes import Context, Workload, _plot


def _regimens(k: int, nodes: int) -> dict[str, Any]:
    plans: dict[str, Any] = {"always": 1, "never": 0}
    start = 1
    while len(plans) < k and start < nodes:
        plans[f"from_{start}"] = tuple([0] * start + [1] * (nodes - start))
        start += 1
    return plans


def build(ctx: Context) -> Workload:
    import cleverly

    opts = ctx.options
    design = dict(ctx.truth.design)
    nodes = len(design["treatment"])
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.LongitudinalTreatment(**design))
    estimand = cleverly.RegimeContrast(
        _regimens(int(opts.get("regimens", 2)), nodes), reference="never"
    )
    kw: dict[str, Any] = {
        "outcome_learner": ctx.outcome_learner(binary=True),
        "pseudo_learner": ctx.learner_for(False),
        "treatment_learner": ctx.treatment_learner(),
        "censoring_learner": ctx.learner_for(True),
        "random_state": ctx.random_state,
        "n_jobs": ctx.n_jobs,
    }
    for key in ("n_folds", "repeats"):
        if key in opts:
            kw[key] = opts[key]
    if ctx.max_memory_bytes is not None:
        kw["max_memory_bytes"] = ctx.max_memory_bytes

    def report(result: Any) -> Any:
        str(result.summary())
        frame = result.diagnostics.support().to_frame()
        if opts.get("assess"):
            str(result.assess().summary())
        return frame

    baseline = ctx.frame[list(design["baseline"])]
    width = pd.get_dummies(baseline, drop_first=True).shape[1]
    history = width + sum(len(block) for block in design.get("time_varying", ())) + nodes
    return Workload(
        plan=lambda: study.planned_fits(estimand, **kw),
        fit=lambda: study.estimate(estimand, **kw),
        report=report,
        plot=_plot if opts.get("plot") else None,
        design_bytes=8 * len(ctx.frame) * (history + 1),
    )
