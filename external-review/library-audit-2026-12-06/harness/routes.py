"""Workloads a cell can run (plan section 4, "Cells").

A route is a function ``build(ctx) -> Workload``. ``ctx`` is a :class:`Context`: the frame, its
truth, the learner set, and the cell's runtime options. The worker times each part of the
returned :class:`Workload` in its own stage: ``plan`` (``planned_fits``, no learner runs),
``fit`` (repeated, cold then warm), ``report`` and ``plot``.

A row adds its own routes in its probes folder and names them in a cell spec as
``"path/to/file.py:build_name"`` (a path relative to the audit folder or absolute) or as
``"module:build_name"``. The routes here are the shared baselines every row can start from.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import pandas as pd


@dataclass
class Context:
    """What a route receives.

    Parameters
    ----------
    frame : pandas.DataFrame
        The cell's data.
    truth : data.Truth
        The law's truth.
    learners : dict
        ``{"regression": ..., "classification": ...}`` from ``learners.learner_set``.
    options : dict
        The spec's ``route_options`` (route-specific keywords).
    n_jobs : int
        The spec's ``n_jobs``.
    random_state : int
        The spec's seed for the fit.
    max_memory_bytes : int or None
        The spec's ``max_memory_bytes``, passed to the fit where the route takes one.
    """

    frame: pd.DataFrame
    truth: Any
    learners: dict[str, Any]
    options: dict[str, Any] = field(default_factory=dict)
    n_jobs: int = 1
    random_state: int = 0
    max_memory_bytes: int | None = None

    def learner_for(self, binary: bool) -> Any:
        """The learner of a nuisance other than the outcome or the treatment (pseudo-outcomes,
        censoring, missingness): a classifier for a binary target, else a regressor."""
        return self.learners["classification" if binary else "regression"]

    def outcome_learner(self, binary: bool) -> Any:
        """The outcome regression's learner (an oracle set gives the law's Q)."""
        return self.learners["outcome_classification" if binary else "outcome_regression"]

    def treatment_learner(self) -> Any:
        """The propensity's learner (an oracle set gives the law's g)."""
        return self.learners["treatment"]


@dataclass
class Workload:
    """The timed parts of a cell. ``fit`` returns the result that ``report`` and ``plot`` read.
    ``plan`` returns a ``PlannedFits`` (or ``None`` when the route has no preview)."""

    fit: Callable[[], Any]
    plan: Callable[[], Any] | None = None
    report: Callable[[Any], Any] | None = None
    plot: Callable[[Any], Any] | None = None
    design_bytes: int | None = None  # a route with a wider design than the covariates says so
    # run after the report stage, outside its timer; its dict is recorded as ``measured``
    measure: Callable[[Any], dict[str, Any]] | None = None


def _runtime(ctx: Context) -> Any:
    from cleverly.methods import Runtime

    return Runtime(random_state=ctx.random_state, n_jobs=ctx.n_jobs,
                   max_memory_bytes=ctx.max_memory_bytes)


def _report(result: Any) -> Any:
    summary = result.summary()
    str(summary)
    return result.to_frame() if hasattr(result, "to_frame") else summary


def _plot(result: Any) -> Any:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = result.plot()
    fig = getattr(out, "figure", None) or (out if hasattr(out, "savefig") else plt.gcf())
    fig.canvas.draw()
    plt.close("all")
    return None


def _estimand(name: str) -> Any:
    import cleverly

    return {
        "ate": cleverly.ATE(), "att": cleverly.ATT(), "atc": cleverly.ATC(),
        "rr": cleverly.RiskRatio(), "or": cleverly.OddsRatio(),
        "ey": cleverly.NaturalCourseMean(),
        "par": cleverly.PopulationAttributableRisk(),
        "paf": cleverly.PopulationAttributableFraction(),
    }[name]


def point_tmle(ctx: Context) -> Workload:
    """Point-treatment TMLE through the study API, the default method with the cell's learners.

    ``route_options``: ``estimand`` (``"ate"`` default; ``att``, ``atc``, ``rr``, ``or``, ``ey``,
    ``par``, ``paf``), ``method`` (a method name or ``None`` for the default), ``cross_fit``
    (default True: the engine default), ``q_bounds`` (needed for a cross-fitted continuous
    outcome; ``"law"`` takes the observed range, which the library warns is not a declared
    support), ``plot`` (default False).
    """
    import cleverly
    from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting

    opts = ctx.options
    y = ctx.frame[ctx.truth.design["outcome"]]
    binary = set(pd.unique(y.dropna())) <= {0, 1}
    design = cleverly.PointTreatment(**ctx.truth.design)
    study = cleverly.CausalStudy(ctx.frame, design=design)
    effect = study.identify(_estimand(opts.get("estimand", "ate")))
    models = ModelSpec(outcome_learner=ctx.outcome_learner(binary),
                       treatment_learner=ctx.treatment_learner())
    q_bounds = opts.get("q_bounds")
    if q_bounds == "law":
        q_bounds = (float(y.min()), float(y.max()))
    targeting = Targeting(q_bounds=tuple(q_bounds)) if q_bounds else Targeting()
    method = TMLEMethod(models=models,
                        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
                        targeting=targeting, runtime=_runtime(ctx))
    return Workload(
        plan=lambda: effect.planned_fits(method),
        fit=lambda: effect.estimate(method),
        report=_report,
        plot=_plot if opts.get("plot") else None,
    )


def noop(ctx: Context) -> Workload:
    """Fits nothing: measures the harness's own import, data and recording cost."""
    return Workload(fit=lambda: None)


ROUTES: dict[str, Callable[[Context], Workload]] = {
    "point_tmle": point_tmle,
    "noop": noop,
}


def resolve(name: str, base_dir: str | None = None) -> Callable[[Context], Workload]:
    """A route by registry name, ``module:function`` or ``path.py:function``."""
    if name in ROUTES:
        return ROUTES[name]
    target, _, attr = name.rpartition(":")
    if not target:
        raise KeyError(f"unknown route {name!r}")
    if target.endswith(".py"):
        import importlib.util
        import os

        path = target if os.path.isabs(target) or base_dir is None else os.path.join(base_dir, target)
        spec = importlib.util.spec_from_file_location(f"audit_route_{abs(hash(path))}", path)
        if spec is None or spec.loader is None:
            raise ImportError(path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    else:
        import importlib

        module = importlib.import_module(target)
    return getattr(module, attr)
