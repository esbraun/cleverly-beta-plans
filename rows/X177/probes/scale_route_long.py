"""X177 longitudinal scale route: an LTMLE fit (always vs never, cross_fit=False unless
``cross_fit`` is set), then one of this row's diagnostics in the report stage.

``route_options``: ``diag`` in ``balance`` (``covariate_balance``, default draws), ``balance0``
(``draws=0``), ``node_weights`` (every regimen, ``to_frame``), ``curve`` (``truncation_curve``
at ``bounds=[0.005, 0.02]``, a full replay per bound), ``support``; ``cross_fit`` (bool).
Writes ``diag-<name>.json`` to ``$X177_OUT``.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import cleverly

    opts = ctx.options
    design = cleverly.LongitudinalTreatment(**ctx.truth.design)
    study = cleverly.CausalStudy(ctx.frame, design=design)
    effect = study.identify(cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never"))
    kw = dict(outcome_learner=ctx.learner_for(False), treatment_learner=ctx.treatment_learner(),
              censoring_learner=ctx.learner_for(True), random_state=ctx.random_state,
              cross_fit=bool(opts.get("cross_fit", False)))
    name = opts["diag"]
    out_dir = os.environ.get("X177_OUT", ".")

    def report(result: Any) -> Any:
        from cleverly.longitudinal import node_weights
        from cleverly.sensitivity import covariate_balance

        t0 = time.perf_counter()
        if name == "balance":
            out = covariate_balance(result, random_state=0); str(out.summary()); rows = len(out.to_frame())
        elif name == "balance0":
            out = covariate_balance(result, draws=0); str(out.summary()); rows = len(out.to_frame())
        elif name == "node_weights":
            rows = 0
            for reg in ("always", "never"):
                out = node_weights(result, regimen=reg); rows += len(out.to_frame())
        elif name == "curve":
            out = result.diagnostics.truncation_curve(bounds=[0.005, 0.02]); str(out.summary()); rows = len(out)
        elif name == "support":
            out = result.diagnostics.support(); str(out.summary()); rows = None
        else:
            raise ValueError(name)
        with open(os.path.join(out_dir, f"diag-{name}.json"), "w") as fh:
            json.dump({"diag": name, "wall": time.perf_counter() - t0, "rows": rows}, fh)
        return out

    return Workload(plan=lambda: effect.planned_fits(**kw), fit=lambda: effect.estimate(**kw), report=report)
