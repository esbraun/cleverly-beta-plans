"""X152 scale routes for the X145 harness (run from the audit folder).

``x152`` route: point TMLE through the study API on one X152 extension, from
``route_options``:
- ``kind``: "missing" (needs data ``missing_outcome: true``; the missingness learner is the
  cell's classifier), "known" (declares the law's own propensity as
  ``treatment_probabilities``; the treatment learner is never fitted), or "cde" (adds a
  binary intermediate ``Z`` drawn from A and x001 with a fixed seed; Y does not read it, so
  the cell measures cost only)
- ``estimand``: ate (default), ey (NaturalCourseMean), par, paf, att
- ``cross_fit``: bool (default True)
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from harness.routes import Context, Workload, _report, _runtime


def x152(ctx: Context) -> Workload:
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod
    from harness import data as hd

    o = ctx.options
    kind = o.get("kind", "missing")
    frame = ctx.frame
    design = dict(ctx.truth.design)
    y = frame[design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    est = {"ate": cleverly.ATE(), "att": cleverly.ATT(), "ey": cleverly.NaturalCourseMean(),
           "par": cleverly.PopulationAttributableRisk(reference=0),
           "paf": cleverly.PopulationAttributableFraction(reference=0)}[o.get("estimand", "ate")]
    extra = {}
    if kind == "known":
        lo, hi, steep = hd.OVERLAP["moderate"]
        g1 = lo + (hi - lo) * hd.expit(steep * hd.propensity_index(frame))
        frame = frame.assign(_p1=g1, _p0=1.0 - g1)
        design["treatment_probabilities"] = {0: "_p0", 1: "_p1"}
    elif kind == "cde":
        rng = np.random.default_rng(152)
        z = rng.binomial(1, hd.expit(0.5 * frame["A"].to_numpy() - 0.3 * frame["x001"].to_numpy()))
        frame = frame.assign(Z=z)
        design["intermediate"] = "Z"
        est = cleverly.ControlledDirectEffect(intermediate=1.0)
        extra["intermediate_learner"] = ctx.learner_for(True)
    if kind == "missing":  # noqa
        pass
    if kind == "missing":
        extra["missingness_learner"] = ctx.learner_for(True)
    effect = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**design)).identify(est)
    models = ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                       treatment_learner=ctx.treatment_learner(), **extra)
    method = TMLEMethod(models=models, cross_fitting=CrossFitting(enabled=bool(o.get("cross_fit", True))),
                        runtime=_runtime(ctx))
    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method), report=_report)
