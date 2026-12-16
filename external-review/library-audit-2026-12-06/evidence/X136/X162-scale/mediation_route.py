"""X162 harness route: a mediation fit through the study API (plan section 4, C6).

``route_options``: ``functional`` (``"natural"`` default, ``"interventional"``, ``"incremental"``),
``cross_fit`` (default True), ``save`` (default True: the report stage writes the result with
``save()`` to a temporary file and prints its size, for X136's saved-size line).

The harness's mediation law has no intermediate confounder and a continuous outcome, so the fit
declares ``q_bounds`` as the observed range of ``Y``, as the X145 fuzzer does. Learners: the
cell's outcome regressor, its treatment classifier (also ``h``), and its regressor for the
pseudo-regressions.
"""

from __future__ import annotations

import os
import tempfile
from typing import Any

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.interventions import Incremental
    from cleverly.methods import CrossFitting, ModelSpec, Runtime, Targeting, TMLEMethod

    opts = ctx.options
    design = cleverly.MediatedTreatment(**ctx.truth.design)
    study = cleverly.CausalStudy(ctx.frame, design=design)
    functional = opts.get("functional", "natural")
    estimand = {
        "natural": cleverly.NaturalMediation(),
        "interventional": cleverly.InterventionalMediation(),
        "incremental": cleverly.IncrementalMediation([Incremental(2.0)]),
    }[functional]
    effect = study.identify(estimand)
    y = ctx.frame[ctx.truth.design["outcome"]]
    models = ModelSpec(
        outcome_learner=ctx.outcome_learner(False),
        treatment_learner=ctx.treatment_learner(),
        pseudo_learner=ctx.learner_for(False),
    )
    method = TMLEMethod(
        models=models,
        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
        targeting=Targeting(q_bounds=(float(y.min()), float(y.max()))),
        runtime=Runtime(random_state=ctx.random_state),
    )

    def report(result: Any) -> Any:
        str(result.summary())
        frame = result.to_frame()
        if opts.get("save", True):
            with tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, "m.joblib")
                result.save(path)
                print(f"SAVED_BYTES {os.path.getsize(path)}", flush=True)
        return frame

    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=report)
