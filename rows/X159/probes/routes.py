"""X159 scale routes for the audit harness (plan section 4).

Options (``route_options``):
- ``method``: "tmle" (projection, default) or "ep".
- ``basis``: "linear" (Linear on the modifiers), "cosine" (Additive cosines of size ``size``),
  "tensor" (Tensor of two Cosine(…, 6) on the first two modifiers), "interactions" (main
  effects and every pairwise product of the k modifiers, interactions(order=2) of Linear), or
  "none" (EP, model=None).
- ``domain``: the half-width of each declared domain (default 6).
- ``k``: number of continuous modifiers x001..x00k (default 5).
- ``size``: cosine size, or for EP model=None the sieve size: an int, "schedule" (the ep-cate
  schedule 3 + floor(log2(n/1000))), or "cv" (the default).
- ``curve``: also build the effect curve on a 20-point grid of x001 and its band, and the
  heterogeneity test, in the report stage.
Domains are (-6, 6) with outside="clip" (the covariates are standard normal margins).
"""
from __future__ import annotations

import math
from typing import Any

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import numpy as np
    import cleverly
    from cleverly.bases import Additive, Cosine, Linear, Modifiers, Sieve, Tensor, interactions

    o = ctx.options
    k = int(o.get("k", 5))
    cols = [f"x{j:03d}" for j in range(1, k + 1)]
    half = float(o.get("domain", 6.0))
    mods = Modifiers(cols, domains={c: (-half, half) for c in cols}, outside="clip")
    basis = o.get("basis", "linear")
    size = o.get("size", 3)
    if basis == "linear":
        model = Linear(cols)
    elif basis == "cosine":
        model = Additive(*[Cosine([c], int(size)) for c in cols]) if k > 1 else Cosine(cols, int(size))
    elif basis == "interactions":
        model = interactions(Additive(*[Linear([c]) for c in cols]), order=2)
    elif basis == "tensor":
        model = Tensor(Cosine([cols[0]], int(size)), Cosine([cols[1]], int(size)))
    else:
        model = None
    scale = o.get("scale", "difference")
    study = cleverly.CausalStudy(ctx.frame, design=cleverly.PointTreatment(**ctx.truth.design))
    effect = study.identify(cleverly.ConditionalContrast(mods, model=model, scale=scale))
    binary = set(np.unique(ctx.frame[ctx.truth.design["outcome"]].to_numpy())) <= {0, 1}
    kw: dict[str, Any] = dict(
        outcome_learner=ctx.outcome_learner(binary), treatment_learner=ctx.treatment_learner(),
        outcome_by_arm=True, random_state=ctx.random_state, n_jobs=ctx.n_jobs,
    )
    if not binary:
        y = ctx.frame[ctx.truth.design["outcome"]]
        kw["q_bounds"] = (float(y.min()), float(y.max()))
    method = o.get("method", "tmle")
    if method == "ep":
        if model is None:
            if size == "schedule":
                sz: Any = lambda n: min(6, max(1, 3 + int(math.floor(math.log2(n / 1000)))))
            else:
                sz = size
            kw["sieve"] = Sieve.default(mods, size=sz)
        args = ("ep",)
    else:
        args = ()

    def report(result: Any) -> Any:
        out = [result.summary()]
        if o.get("curve"):
            grid = {c: [0.0] * 20 for c in cols}
            grid[cols[0]] = list(np.linspace(-2, 2, 20))
            if method == "ep":
                out.append(result.predict(grid))
            else:
                out.append(result.heterogeneity_test())
                curve = result.effect_curve(grid=grid, random_state=0)
                out.append(curve.predict(grid, interval=True))
                out.append(curve.summary())
        return out

    return Workload(plan=lambda: effect.planned_fits(*args, **kw),
                    fit=lambda: effect.estimate(*args, **kw), report=report)
