"""X158 harness route: DoseResponseCurve through the study API on a continuous point dose.

route_options: ``doses`` (default 3: -1, 0, 1), ``bandwidths`` (default (0.5, 1.0)),
``support`` (default (-2, 2)), ``density_bins`` (default None: the package default),
``outcome`` binary unless the data say otherwise (then q_bounds from the data range).
"""
from __future__ import annotations

import numpy as np

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.dose_response import DoseResponse

    opts = dict(ctx.options)
    n_doses = int(opts.get("doses", 3))
    doses = tuple(np.linspace(-1.0, 1.0, n_doses)) if n_doses > 1 else (0.0,)
    bandwidths = tuple(opts.get("bandwidths", (0.5, 1.0)))
    support = tuple(opts.get("support", (-2.0, 2.0)))
    curve = DoseResponse(doses=doses, bandwidths=bandwidths, support=support)
    design = dict(ctx.truth.design)
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**design))
    effect = study.identify(cleverly.DoseResponseCurve(curve))
    y = ctx.frame[design["outcome"]]
    binary = set(np.unique(y)) <= {0, 1}
    kw = dict(
        outcome_learner=ctx.outcome_learner(binary=binary),
        treatment_learner=ctx.learner_for(binary=True),
        random_state=ctx.random_state,
        n_jobs=ctx.n_jobs,
    )
    if opts.get("density_bins") is not None:
        kw["density_bins"] = int(opts["density_bins"])
    if not binary:
        kw["q_bounds"] = (float(y.min()) - 1.0, float(y.max()) + 1.0)
    if opts.get("n_folds") is not None:
        kw["n_folds"] = int(opts["n_folds"])
    return Workload(
        plan=lambda: effect.planned_fits(**kw),
        fit=lambda: effect.estimate(**kw),
        report=lambda r: (r.summary(), r.to_frame()),
        plot=_plot,
    )


def _plot(result):
    from cleverly import plotting

    return plotting.curve(result)
