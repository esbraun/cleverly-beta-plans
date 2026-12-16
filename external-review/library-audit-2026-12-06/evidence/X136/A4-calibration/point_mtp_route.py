"""Point MTP route for the X142 part 3 calibration cells (plans rows/X142/plan-part3.md, section 3).

A continuous dose under two ``Shift`` policies, fitted by ``TMLE`` on data prepared in the build
stage, so the fit's peak lies above the prepared data. ``route_options``:

- ``ratio``: ``"density"`` (default) or ``"classifier"``;
- ``density_bins``: the core bin count on the density route (default ``None``, the default bins);
- ``n_folds`` (default 3), ``n_bootstrap`` (default 0);
- ``msm``: true fits a continuous-dose MSM alone (no policy), on the density.

``measure`` records the counts the point memory guard predicted from (``counts``) and its phases,
so ``tests/diagnostics/x136_point_memory/generate.py`` can read the record.
"""

from __future__ import annotations

import dataclasses
from typing import Any

import numpy as np

from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    from cleverly.data import CausalData
    from cleverly.estimators import TMLE, _memory
    from cleverly.interventions import Shift
    from cleverly.msm import MSM

    opts = ctx.options
    design = ctx.truth.design
    data = CausalData.from_frame(
        ctx.frame,
        outcome=design["outcome"],
        treatment=design["treatment"],
        covariates=list(design["adjustment"]),
        treatment_kind="continuous",
    )
    dose = np.asarray(data.treatment, dtype=float)
    settings: dict[str, Any] = {
        "n_folds": int(opts.get("n_folds", 3)),
        "n_bootstrap": int(opts.get("n_bootstrap", 0)) or None,
        "simultaneous": False,
        "random_state": ctx.random_state,
        "n_jobs": ctx.n_jobs,
        "max_memory_bytes": ctx.max_memory_bytes,
        "density_bins": opts.get("density_bins"),
    }
    if opts.get("msm"):
        quantiles = np.quantile(dose, [0.25, 0.5, 0.75])
        settings["msm"] = MSM.linear(doses=[float(q) for q in quantiles])
    else:
        settings["policies"] = [
            Shift(1.0, cap=float(np.median(dose)), name="capped"),
            Shift(0.5, cap=None, name="half"),
        ]
        settings["ratio"] = opts.get("ratio", "density")
    binary = set(np.unique(np.asarray(data.outcome))) <= {0.0, 1.0}
    seen: list[Any] = []
    original = _memory.predict

    def recording(counts: Any) -> Any:
        prediction = original(counts)
        seen.append(prediction)
        return prediction

    _memory.predict = recording

    def estimator() -> Any:
        return TMLE(
            outcome_learner=ctx.outcome_learner(binary),
            treatment_learner=ctx.treatment_learner(),
            **settings,
        )

    def measure(result: Any) -> dict[str, Any]:
        if not seen:
            return {"counts": None}
        p = seen[0]
        return {
            "counts": dataclasses.asdict(p.counts),
            "phases": {
                "nuisance": p.nuisance,
                "mechanism": p.mechanism,
                "band": p.band,
                "bootstrap": p.bootstrap,
                "jackknife": p.jackknife,
                "msm": p.msm,
                "workers": p.workers,
            },
            "predicted": p.predicted,
            "checks": len(seen),
        }

    return Workload(
        plan=lambda: estimator()._resolved(data)._planned_fits(data),
        fit=lambda: estimator().fit(data),
        report=lambda result: str(result.summary()),
        measure=measure,
    )
