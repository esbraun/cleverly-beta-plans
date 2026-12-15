"""X173 scale route: generated-outcome ``refute()`` tests on a point TMLE fit, X145 harness.

The base fit runs once in the harness's ``build`` stage; each timed ``fit`` stage is one
``refute`` call of one generated-outcome test, so ``fits[k]`` reads the test's own cost.
``route_options``: ``test`` (one of "simulated_outcome", "dummy_outcome", "plasmode",
"reassignment"), ``n_replicates`` (20), ``cross_fit`` (True). On a binary outcome the test gets
the matching declaration of the user guide's table: ``BernoulliAdjustmentOutcome()`` for
``simulated_outcome`` and ``plasmode``, ``BernoulliAdjustmentOutcome(effect=0,
adjustment_scale=0)`` for ``dummy_outcome``; on a continuous outcome with no ``q_bounds`` the
defaults. ``reassignment`` takes no declaration.
"""

from __future__ import annotations

import types
from typing import Any

import pandas as pd

from harness.routes import Context, Workload, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod
    from cleverly.validation import BernoulliAdjustmentOutcome, planned_refits, refute

    opts = ctx.options
    test = str(opts["test"])
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.ATE())
    method = TMLEMethod(
        models=ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                         treatment_learner=ctx.treatment_learner()),
        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
        runtime=_runtime(ctx),
    )
    base = effect.estimate(method)
    call: dict[str, Any] = dict(
        tests=(test,), n_replicates=int(opts.get("n_replicates", 20)), random_state=ctx.random_state,
    )
    if binary and test in ("simulated_outcome", "plasmode"):
        call["simulated_outcome"] = BernoulliAdjustmentOutcome()
    if binary and test == "dummy_outcome":
        call["dummy_outcome"] = BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)

    def plan() -> Any:
        planned = planned_refits(base, **call)
        return types.SimpleNamespace(
            total_fits=planned.total_learner_fits,
            total_candidate_fits=planned.total_candidate_fits,
            exact=planned.exact, min_fits=planned.min_fits, folds=None,
            text=str(planned),
        )

    def report(r: Any) -> Any:
        str(r.summary())
        return r.to_frame()

    return Workload(plan=plan, fit=lambda: refute(base, **call), report=report)
