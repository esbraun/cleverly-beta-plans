"""X150 scale routes for the X145 harness (run from the audit folder).

``options`` route: point TMLE through the study API with one X150 option set from
``route_options``:
- ``estimand``: ate (default), att, atc, rr, or, ey (CounterfactualMean, all arms)
- ``repeats``: int (sets simultaneous=False, see X150-F3)
- ``outcome_by_arm``, ``screen_treatment``: bool
- ``scheme``: "pooled" (default), "fold", "eval" (cv_evaluation)
- ``cross_fit``: bool (default True)
- ``algorithm``: "iterative" (default) or "one_step"
- ``q_bounds``: "law" takes the observed range (continuous outcome)
"""
from __future__ import annotations
import pandas as pd
from harness.routes import Context, Workload, _report, _runtime


def options(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, Inference, ModelSpec, TMLEMethod, Targeting

    o = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    est = {"ate": cleverly.ATE, "att": cleverly.ATT, "atc": cleverly.ATC,
           "rr": cleverly.RiskRatio, "or": cleverly.OddsRatio,
           "ey": cleverly.CounterfactualMean}[o.get("estimand", "ate")]()
    effect = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design)).identify(est)
    scheme = o.get("scheme", "pooled")
    cf = CrossFitting(enabled=bool(o.get("cross_fit", True)), repeats=int(o.get("repeats", 1)),
                      targeting_scheme="fold" if scheme == "fold" else "pooled",
                      fold_evaluation=scheme == "eval")
    qb = o.get("q_bounds")
    if qb == "law":
        qb = (float(y.min()), float(y.max()))
    tg = Targeting(algorithm=o.get("algorithm", "iterative"), **({"q_bounds": tuple(qb)} if qb else {}))
    inf = Inference(simultaneous=False) if int(o.get("repeats", 1)) > 1 else Inference()
    models = ModelSpec(outcome_learner=ctx.outcome_learner(binary), treatment_learner=ctx.treatment_learner(),
                       outcome_by_arm=bool(o.get("outcome_by_arm", False)),
                       screen_treatment=bool(o.get("screen_treatment", False)))
    method = TMLEMethod(models=models, cross_fitting=cf, targeting=tg, inference=inf, runtime=_runtime(ctx))
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method), report=_report)
