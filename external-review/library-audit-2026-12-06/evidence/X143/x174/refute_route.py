"""X174 scale route: longitudinal ``refute()`` tests on an LTMLE fit, X145 harness.

The base LTMLE fit (static always/never regimens) runs in the harness's ``build`` stage; each
timed ``fit`` stage is one ``refute`` call of one test, so ``fits[k]`` reads the test's own
cost. ``route_options``: ``test`` ("placebo" with the default Markov kernel,
"future_treatment" with an independent standard-normal control at ``future_treatment_node=1``,
"random_common_cause" with ``noise_nodes``, or "fit" for the base fit itself, the per-refit
reference); ``n_replicates`` (20); ``n_folds`` (the LTMLE default when absent);
``noise_nodes`` (False).
"""

from __future__ import annotations

import types
from typing import Any

import numpy as np
import pandas as pd

from harness.routes import Context, Workload

ESTIMAND = "ate_regimen[always vs never]"


def build(ctx: Context) -> Workload:
    from cleverly.longitudinal import LTMLE
    from cleverly.validation import planned_refits, refute

    opts = ctx.options
    test = str(opts["test"])
    design = dict(ctx.truth.design)
    y = ctx.frame[design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    settings: dict[str, Any] = dict(
        outcome_learner=ctx.outcome_learner(binary),
        pseudo_learner=ctx.learner_for(False),
        treatment_learner=ctx.treatment_learner(),
        censoring_learner=ctx.learner_for(True),
        random_state=ctx.random_state,
        n_jobs=ctx.n_jobs,
    )
    if "n_folds" in opts:
        settings["n_folds"] = int(opts["n_folds"])

    def estimator() -> Any:
        return LTMLE({"always": 1, "never": 0}, **settings)

    if test == "fit":
        def fit_once() -> Any:
            return estimator().fit(ctx.frame, **design)

        return Workload(fit=fit_once, plan=None, report=lambda r: r.summary())

    base = estimator().fit(ctx.frame, **design)
    estimand = ESTIMAND if ESTIMAND in base.estimates else next(
        k for k in base.estimates if k.startswith("ate_regimen")
    )
    call: dict[str, Any] = dict(
        estimand=estimand, tests=(test,), random_state=ctx.random_state,
    )
    if test != "future_treatment":
        call["n_replicates"] = int(opts.get("n_replicates", 20))
    if test == "future_treatment":
        call["future_treatment_control"] = np.random.default_rng(ctx.random_state + 1).standard_normal(len(ctx.frame))
        call["future_treatment_node"] = int(opts.get("future_treatment_node", 1))
    if test == "random_common_cause":
        call["noise_nodes"] = bool(opts.get("noise_nodes", False))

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
