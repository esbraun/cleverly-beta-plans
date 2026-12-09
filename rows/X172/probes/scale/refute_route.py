"""X172 scale route: ``refute()`` on a point TMLE fit, through the X145 harness.

The base fit runs once in the harness's ``build`` stage; each timed ``fit`` stage is one
``refute`` call, so ``fits[k]`` reads the refutation's own cost. ``route_options``:
``tests`` (list, default ["placebo", "random_common_cause", "subset"]), ``n_replicates`` (20),
``cross_fit`` (True), ``sample_limit`` (None), ``refute_options`` (extra ``refute`` keywords),
a ``negative_control_outcome`` test gets a control of the outcome's family built from the
first numeric covariate plus noise.
"""

from __future__ import annotations

import types
from typing import Any

import numpy as np
import pandas as pd

from harness.routes import Context, Workload, _runtime


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod
    from cleverly.validation import planned_refits, refute

    opts = ctx.options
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
        tests=tuple(opts.get("tests", ("placebo", "random_common_cause", "subset"))),
        n_replicates=int(opts.get("n_replicates", 20)),
        random_state=ctx.random_state,
        **opts.get("refute_options", {}),
    )
    if opts.get("sample_limit") is not None:
        call["sample_limit"] = int(opts["sample_limit"])
    if "negative_control_outcome" in call["tests"]:
        first = ctx.frame.select_dtypes("number").columns[0]
        rng = np.random.default_rng(ctx.random_state)
        x = ctx.frame[first].to_numpy(dtype=float)
        # A control of the outcome's family: a continuous control on a classifier fit is
        # finding X172-F1, not a scale reading.
        if binary:
            call["negative_control_outcome"] = rng.binomial(1, 1.0 / (1.0 + np.exp(-x))).astype(float)
        else:
            call["negative_control_outcome"] = x + rng.normal(size=len(x))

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
