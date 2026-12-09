"""X164 scale route: SDR through the study API, default settings, end of study or repeated.

``CausalStudy(frame, design=LongitudinalTreatment(...)).estimate(RegimeContrast(...),
method="sdr", **learners)``, the path a user takes, with the cell's learners and every other
setting at its default (``n_folds=10``, ``g_bounds``).  ``planned_fits`` is the study's preview.

``route_options``:
- ``repeated`` (default False): replace the end-of-study ``Y`` with a repeated outcome at every
  node, ``Y{t} = 1{L{t+1}_1 > 0}`` for t below the last node and ``Y{K-1} = Y``.  ``L{t+1}`` is
  drawn after ``A_t`` and is NaN exactly when the unit was censored by node t, so ``Y_t`` is
  observed on every row uncensored through t, as ``Repeated`` requires.  The reference
  workload's "repeated outcomes at 5 nodes" (X164 extra focus).
- ``n_folds``, ``repeats``: passed through when given.
- ``plot``: draw ``result.plot()``.

Learners: outcome ``ctx.outcome_learner(binary=True)``; pseudo-outcome ``ctx.learner_for(False)``;
treatment ``ctx.treatment_learner()``; censoring ``ctx.learner_for(True)``.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from harness.routes import Context, Workload, _plot


def build(ctx: Context) -> Workload:
    import cleverly

    opts = ctx.options
    design = dict(ctx.truth.design)
    nodes = len(design["treatment"])
    frame = ctx.frame
    if opts.get("repeated"):
        frame = frame.copy()
        names = []
        for t in range(nodes):
            name = f"Yr{t}"
            if t < nodes - 1:
                source = frame[f"L{t + 1}_1"]
                frame[name] = np.where(source.isna(), np.nan, (source > 0).astype(float))
            else:
                frame[name] = frame["Y"]
            names.append(name)
        frame = frame.drop(columns=["Y"])
        design["outcome"] = cleverly.Repeated(names)
    design = {k: (tuple(tuple(b) for b in v) if k == "time_varying" else (tuple(v) if isinstance(v, list) else v))
              for k, v in design.items()}
    study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**design))
    estimand = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
    kw: dict[str, Any] = {
        "method": "sdr",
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
        return result.diagnostics.support().to_frame()

    baseline = frame[list(design["baseline"])]
    width = pd.get_dummies(baseline, drop_first=True).shape[1]
    history = width + sum(len(block) for block in design.get("time_varying", ())) + 2 * nodes
    return Workload(
        plan=lambda: study.planned_fits(estimand, **kw),
        fit=lambda: study.estimate(estimand, **kw),
        report=report,
        plot=_plot if opts.get("plot") else None,
        design_bytes=8 * len(frame) * (history + 1),
    )
