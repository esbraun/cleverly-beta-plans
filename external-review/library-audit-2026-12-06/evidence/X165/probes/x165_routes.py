"""X165 scale routes for the audit harness: SNMM, blip projection, learned regimen, separable effects.

Each route calls the class directly (the documented entry: a study cannot declare these fits),
with the cell's learners and every other setting at its default unless ``route_options`` says so.
``planned_fits`` is the estimator's own preview where it has one.

Data: ``family=longitudinal`` with ``censoring=False`` for SNMM (it refuses censoring) and
BlipProjection; ``censoring=True`` and ``nodes=2`` or ``3`` for the learned regimen (binary nodes);
``family=discrete_survival`` for separable effects, whose single event is split into two causes
here by a fixed coin on ``x002`` (seeded), with ``intervals`` as the grid.

route_options:
- ``features``: number of baseline covariates declared as blip features at every node (default 0:
  the intercept only), the extra-focus stress of the row (blip design width).
- ``n_folds``: passed through when given.
- ``nodes``: SNMM/blip: restrict to the first k treatment nodes (default all).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from harness.routes import Context, Workload


def _covariate_width(frame: pd.DataFrame, baseline: list[str]) -> int:
    return pd.get_dummies(frame[baseline], drop_first=True).shape[1]


def _design(ctx: Context) -> dict[str, Any]:
    design = dict(ctx.truth.design)
    k = ctx.options.get("nodes")
    if k:
        design["treatment"] = design["treatment"][:k]
        design["time_varying"] = design["time_varying"][:k]
        if "censoring" in design:
            design["censoring"] = design["censoring"][:k]
    return design


def _features(ctx: Context, design: dict[str, Any]) -> dict[int, list[str]] | None:
    m = int(ctx.options.get("features", 0))
    if not m:
        return None
    numeric = [c for c in design["baseline"] if pd.api.types.is_float_dtype(ctx.frame[c])][:m]
    return {t: list(numeric) for t in range(1, len(design["treatment"]) + 1)}


def _kw(ctx: Context) -> dict[str, Any]:
    kw: dict[str, Any] = {"random_state": ctx.random_state, "n_jobs": ctx.n_jobs}
    if "n_folds" in ctx.options:
        kw["n_folds"] = ctx.options["n_folds"]
    return kw


def _workload(ctx: Context, est: Any, fit_kw: dict[str, Any], design: dict[str, Any]) -> Workload:
    width = _covariate_width(ctx.frame, list(design["baseline"])) + sum(
        len(b) for b in design.get("time_varying", ())) + len(design["treatment"])

    def report(result: Any) -> Any:
        str(result.summary())
        return result.to_frame()

    return Workload(
        # The direct classes have no public preview; the private one is what a study would call.
        plan=(lambda: est._planned_fits(ctx.frame, **fit_kw)) if hasattr(est, "_planned_fits") else None,
        fit=lambda: est.fit(ctx.frame, **fit_kw),
        report=report,
        design_bytes=8 * len(ctx.frame) * (width + 1),
    )


def snmm(ctx: Context) -> Workload:
    from cleverly.longitudinal import StructuralNestedMean

    design = _design(ctx)
    k = len(design["treatment"])
    est = StructuralNestedMean(
        {"always": [1] * k, "never": [0] * k}, reference="never",
        blip_features=_features(ctx, design),
        outcome_learner=ctx.outcome_learner(binary=True),
        treatment_learner=ctx.treatment_learner(),
        regression_learner=ctx.learner_for(False),
        **_kw(ctx),
    )
    return _workload(ctx, est, {k_: v for k_, v in design.items() if k_ != "censoring"}, design)


def blip(ctx: Context) -> Workload:
    from cleverly.longitudinal import BlipProjection

    design = _design(ctx)
    est = BlipProjection(
        features=_features(ctx, design),
        outcome_learner=ctx.outcome_learner(binary=True),
        pseudo_learner=ctx.learner_for(False),
        treatment_learner=ctx.treatment_learner(),
        censoring_learner=ctx.learner_for(True),
        **_kw(ctx),
    )
    return _workload(ctx, est, design, design)


def learned(ctx: Context) -> Workload:
    from cleverly.longitudinal import LTMLE, LearnedRegimen

    design = _design(ctx)
    est = LTMLE(
        regimens=LearnedRegimen(),
        outcome_learner=ctx.outcome_learner(binary=True),
        pseudo_learner=ctx.learner_for(False),
        treatment_learner=ctx.treatment_learner(),
        censoring_learner=ctx.learner_for(True),
        **_kw(ctx),
    )
    return _workload(ctx, est, design, design)


def separable(ctx: Context) -> Workload:
    from cleverly import CausalStudy, RegimeContrast, TimeToEvent
    from cleverly.longitudinal import Separable

    frame = ctx.frame.copy()
    rng = np.random.default_rng(12345)
    second = rng.random(len(frame)) < 1 / (1 + np.exp(-frame["x002"].to_numpy(dtype=float)))
    frame["E2"] = np.where((frame["E"] == 1) & second, 2, frame["E"]).astype(int)
    baseline = [c for c in frame.columns if c.startswith("x")]
    grid = tuple(range(1, int(ctx.options.get("intervals", 20)) + 1))
    study = CausalStudy(frame, design=TimeToEvent(time="T", event="E2", treatment="A", baseline=tuple(baseline),
                                                  grid=grid, causes={1: "y", 2: "d"}))
    estimand = RegimeContrast({"arm0": 0, "split": Separable(arms={"y": 1, "d": 0}, first="d")},
                              reference="arm0", horizons=(grid[-1],))
    kw = {"survival_model": "hazard", "targeting": "one_step",
          "outcome_learner": ctx.outcome_learner(binary=True), "treatment_learner": ctx.treatment_learner(),
          "censoring_learner": ctx.learner_for(True), "random_state": ctx.random_state, "n_jobs": ctx.n_jobs}

    def report(result: Any) -> Any:
        str(result.summary())
        return result.to_frame()

    return Workload(plan=lambda: study.planned_fits(estimand, **kw), fit=lambda: study.estimate(estimand, **kw),
                    report=report, design_bytes=8 * len(frame) * (len(baseline) + 2))
