"""X160 scale routes for the X145 harness (run from the audit folder).

``rank``: ``rank_exposures`` on the point law. Candidates are the law's binary covariates
(b001.., 20 at p = 100) plus, when ``route_options["m"]`` exceeds them, synthetic binary columns
``s<j>`` drawn with a fixed seed (Y does not read them). The covariates are every other column of
the law's covariate block, so the design of each candidate's fit is the encoded covariate block
plus the other candidates (``adjust_for_other_candidates=True``, the default). Options: ``m``
(default 20), ``keep_fits`` (default True, the library default), ``cross_fit`` (default True),
``report`` (``"frame"`` default: ``to_frame()``; ``"validate"``: ``ranking.validate()``;
``"assess"``: ``ranking.assess(include_refits=False)``; the report stage is timed on its own).
For ``validate`` and ``assess`` with kept fits, the route counts ``_CovariateStore.design`` calls
in the report stage (``report_design_builds``). After it, outside its timer, it rebuilds the
candidates at positions 0, m//4, m//2, 3m//4 and m - 1, one at a time, and times the same call on
each fit alone, with a fresh assessment cache and the rebuild left out (``standalone``; X160-F2
composer-overhead line), then repeats the call untimed under tracemalloc for its live peak.

``curve``: ``IdentifiedEffect.targeting_curve`` of ``ConditionalContrast(Modifiers(["x001",
"b001"]))`` on the point law, with an external score ``S`` computed by a fixed rule from x001 and
b001 (the law's tau plus fixed noise). Defaults: grid tenths, groups 5, n_half_samples 2000.
Options: ``n_half_samples``, ``q_bounds`` (needed for a continuous outcome).
"""
from __future__ import annotations

import gc
import time

import numpy as np
import pandas as pd

from harness.routes import Context, Workload


def rank(ctx: Context) -> Workload:
    import cleverly
    from cleverly.estimators import TMLE

    o = ctx.options
    frame = ctx.frame
    design = dict(ctx.truth.design)
    covs = list(design["adjustment"])
    binaries = [c for c in covs if c.startswith("b")]
    m = int(o.get("m", len(binaries)))
    extra = {}
    rng = np.random.default_rng(160)
    for j in range(len(binaries), m):
        extra[f"s{j + 1:03d}"] = rng.binomial(1, 0.4, len(frame)).astype(np.int8)
    if extra:
        frame = pd.concat([frame, pd.DataFrame(extra, index=frame.index)], axis=1)
    candidates = (binaries + list(extra))[:m]
    covariates = [c for c in covs if c not in candidates]
    y = frame[design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    cross = bool(o.get("cross_fit", True))
    est = TMLE(outcome_learner=ctx.outcome_learner(binary), treatment_learner=ctx.treatment_learner(),
               cross_fit=cross, random_state=ctx.random_state, n_jobs=ctx.n_jobs,
               **({} if binary or not cross else {"q_bounds": tuple(o.get("q_bounds", (-10.0, 10.0)))}))
    kw = dict(outcome=design["outcome"], candidates=tuple(candidates), covariates=tuple(covariates),
              estimator=est)
    keep = bool(o.get("keep_fits", True))
    reports = {"frame": lambda r: r.to_frame(), "validate": lambda r: r.validate(),
               "assess": lambda r: r.assess(include_refits=False)}
    kind = str(o.get("report", "frame"))
    report = reports[kind]
    measure = None
    if kind != "frame" and keep:
        report, measure = _measured_report(kind, report, m)
    return Workload(plan=lambda: cleverly.rank_exposures_plan(frame, **kw),
                    fit=lambda: cleverly.rank_exposures(frame, keep_fits=keep, **kw),
                    report=report, measure=measure)


def _measured_report(kind, report, m):
    """The report with its design builds counted, and the standalone timing that follows it."""
    from cleverly.exposure_ranking import _CovariateStore

    counts = {"report_design_builds": 0}

    def counted(ranking):
        original = _CovariateStore.design

        def design(self, *args, **kwargs):
            counts["report_design_builds"] += 1
            return original(self, *args, **kwargs)

        _CovariateStore.design = design
        try:
            return report(ranking)
        finally:
            _CovariateStore.design = original

    operations = {"validate": lambda fit: fit.validate(),
                  "assess": lambda fit: fit.assess(include_refits=False)}

    def standalone(ranking):
        # Each rebuilt fit shares its kept fit's ``assessment_cache``, which the report has just
        # filled, so a timed call would read the cache (pass 2 measured about 0.005 s). Each pick
        # gets a fresh, empty cache: the call does the operation's whole work, the rebuild left
        # out. A second, untimed call under tracemalloc gives the operation's live peak above the
        # rebuilt fit, in bytes (``live_peaks``), for the memory row.
        import tracemalloc

        from cleverly._assessment_cache import AssessmentCache
        from cleverly.utils.memory import return_freed_heap

        names = list(ranking.fits)
        picks = sorted({0, m // 4, m // 2, (3 * m) // 4, m - 1})
        walls, live_peaks = [], []
        for index in picks:
            fit = ranking.fits[names[index]]
            object.__setattr__(fit, "assessment_cache", AssessmentCache())
            gc.collect()
            return_freed_heap()
            start = time.perf_counter()
            operations[kind](fit)
            walls.append(time.perf_counter() - start)
            object.__setattr__(fit, "assessment_cache", AssessmentCache())
            gc.collect()
            tracemalloc.start()
            base = tracemalloc.get_traced_memory()[0]
            operations[kind](fit)
            live_peaks.append(tracemalloc.get_traced_memory()[1] - base)
            tracemalloc.stop()
            del fit
            gc.collect()
            return_freed_heap()
        mean = sum(walls) / len(walls)
        return {**counts, "m": m, "standalone": {
            "candidates": [names[i] for i in picks], "walls": walls, "mean": mean,
            "fresh_cache": True, "live_peaks": live_peaks}}

    return counted, standalone


def curve(ctx: Context) -> Workload:
    import cleverly
    from cleverly.bases import Modifiers
    from cleverly.methods import CrossFitting, ModelSpec, Targeting, TMLEMethod

    o = ctx.options
    frame = ctx.frame
    design = dict(ctx.truth.design)
    noise = np.random.default_rng(161).normal(0, 0.3, len(frame))
    frame = frame.assign(S=1.0 + 0.5 * frame["x001"].to_numpy() - 0.3 * frame["b001"].to_numpy() + noise)
    y = frame[design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**design))
    effect = study.identify(cleverly.ConditionalContrast(Modifiers(["x001", "b001"])))
    q_bounds = o.get("q_bounds")
    kw = dict(outcome_learner=ctx.outcome_learner(binary), treatment_learner=ctx.treatment_learner(),
              random_state=ctx.random_state, n_jobs=ctx.n_jobs)
    if q_bounds:
        kw["q_bounds"] = tuple(q_bounds)
    method = TMLEMethod(models=ModelSpec(outcome_learner=kw["outcome_learner"],
                                         treatment_learner=kw["treatment_learner"]),
                        targeting=Targeting(q_bounds=tuple(q_bounds)) if q_bounds else Targeting(),
                        cross_fitting=CrossFitting(enabled=True))
    return Workload(
        plan=lambda: effect.planned_fits(method),
        fit=lambda: effect.targeting_curve("S", computed_from=["x001", "b001"], score_kind="external",
                                           n_half_samples=int(o.get("n_half_samples", 2000)), **kw),
        report=lambda r: r.to_frame(),
    )
