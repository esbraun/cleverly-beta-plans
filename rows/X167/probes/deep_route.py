"""X167 scale route: Deep LTMLE (LTMLE with joint_learner=TDTransformer) at the end of study.

The joint learner is reachable only through the estimator object (the study API refuses
``joint_learner=``), so the route fits ``LTMLE(regimens, joint_learner=TDTransformer(...))``
on the harness longitudinal law, always against never.  Every other setting is at its default.

``route_options``:
- ``network``: "tiny" (d_model 8, one layer, one epoch: isolates token and copy memory and the
  library's own overhead), "default" (``TDTransformer()`` as shipped: the wall-time class) or
  "ensemble" (``TDTransformer.full_path_ensemble()``, the opt-in five-network fit; the estimator
  keeps its default ``joint_initial``, so this cell times the networks, not the stack).
- ``max_epochs``: override the epoch count of either network.
- ``n_folds``: passed through when given.

``design_bytes`` is the widest float64 history design, as in the X163 LTMLE route, so the
"designs" multiple compares like with like.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    from cleverly.learners.torch import TDTransformer
    from cleverly.longitudinal import LTMLE

    opts = ctx.options
    design = dict(ctx.truth.design)
    nodes = len(design["treatment"])
    if opts.get("network", "tiny") == "tiny":
        net_kw: dict[str, Any] = {"d_model": 8, "n_heads": 2, "n_layers": 1, "d_ff": 16, "max_epochs": 1}
    else:
        net_kw = {}
    ensemble = opts.get("network") == "ensemble"
    if "max_epochs" in opts:
        net_kw["max_epochs"] = int(opts["max_epochs"])
    est_kw: dict[str, Any] = {"random_state": ctx.random_state, "n_jobs": ctx.n_jobs}
    if "n_folds" in opts:
        est_kw["n_folds"] = opts["n_folds"]

    def fit() -> Any:
        est = LTMLE(
            {"always": 1, "never": 0},
            joint_learner=(
                TDTransformer.full_path_ensemble(random_state=0, **net_kw)
                if ensemble
                else TDTransformer(random_state=0, **net_kw)
            ),
            **est_kw,
        )
        return est.fit(ctx.frame, **design)

    def report(result: Any) -> Any:
        str(result.summary())
        return result.to_frame()

    baseline = ctx.frame[list(design["baseline"])]
    width = pd.get_dummies(baseline, drop_first=True).shape[1]
    history = width + sum(len(block) for block in design.get("time_varying", ())) + nodes
    return Workload(
        plan=None,
        fit=fit,
        report=report,
        design_bytes=8 * len(ctx.frame) * (history + 1),
    )
