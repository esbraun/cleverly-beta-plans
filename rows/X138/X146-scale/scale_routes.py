"""X146 scale routes (C6): the point ATE with learner-side choices the shared route does not make.

Named in a cell spec as ``"../../rows/X138/X146-scale/scale_routes.py:build"``. ``route_options``:

- ``learner``: ``"cell"`` (the spec's learner set, as ``point_tmle``), ``"sl_cb_lgbm"``
  (a ``SuperLearner`` of CatBoost and LightGBM in each slot, each candidate instrumented),
  ``"lgbm"`` (LightGBM alone in each slot, instrumented), or
  ``"glm"`` (``cleverly.learners.GLM`` in each slot, instrumented).
- ``screen_treatment``: ``ModelSpec(screen_treatment=True)``.
- ``keep_learners``: ``Runtime(keep_learners=True)``; the report stage then pickles the result
  and writes its size in bytes to ``size_file`` (an absolute path in the cell's scratch).
- ``cross_fit`` (default True).

The outcome is binary in every X146 cell. LightGBM mirrors L1: 500 trees, 63 leaves (the leaf
count of a depth-6 tree), learning rate 0.05, seed 0, 4 threads.
"""

from __future__ import annotations

import pickle
from typing import Any

from harness.learners import instrument, l1
from harness.routes import Context, Workload, _report, _runtime


def _lgbm(task: str, threads: int) -> Any:
    from lightgbm import LGBMClassifier, LGBMRegressor

    cls = LGBMClassifier if task == "classification" else LGBMRegressor
    return cls(n_estimators=500, num_leaves=63, learning_rate=0.05, random_state=0,
               n_jobs=threads, verbose=-1)


def _sl(threads: int) -> Any:
    from cleverly.learners import SuperLearner

    library = [("catboost", instrument(l1("classification", thread_count=threads))),
               ("lightgbm", instrument(_lgbm("classification", threads)))]
    return SuperLearner(library=library, task="classification")


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly.learners import GLM
    from cleverly.methods import CrossFitting, ModelSpec, Runtime, TMLEMethod

    opts = ctx.options
    kind = opts.get("learner", "cell")
    threads = int(opts.get("threads", 4))
    if kind == "cell":
        outcome, treatment = ctx.outcome_learner(True), ctx.treatment_learner()
    elif kind == "sl_cb_lgbm":
        outcome, treatment = _sl(threads), _sl(threads)
    elif kind == "lgbm":
        outcome = instrument(_lgbm("classification", threads))
        treatment = instrument(_lgbm("classification", threads))
    elif kind == "glm":
        outcome, treatment = instrument(GLM()), instrument(GLM())
    else:
        raise ValueError(f"unknown learner kind {kind!r}")
    design = cleverly.PointTreatment(**ctx.truth.design)
    effect = cleverly.CausalStudy(ctx.frame, design=design).identify(cleverly.ATE())
    models = ModelSpec(outcome_learner=outcome, treatment_learner=treatment,
                       screen_treatment=bool(opts.get("screen_treatment", False)))
    base = _runtime(ctx)
    runtime = Runtime(random_state=base.random_state, n_jobs=base.n_jobs,
                      max_memory_bytes=base.max_memory_bytes,
                      keep_learners=bool(opts.get("keep_learners", False)))
    method = TMLEMethod(models=models,
                        cross_fitting=CrossFitting(enabled=bool(opts.get("cross_fit", True))),
                        runtime=runtime)
    size_file = opts.get("size_file")

    def report(result: Any) -> Any:
        out = _report(result)
        if size_file:
            with open(size_file, "a") as fh:
                fh.write(f"{len(pickle.dumps(result))}\n")
        return out

    return Workload(plan=lambda: effect.planned_fits(method), fit=lambda: effect.estimate(method),
                    report=report)
