"""X17 mutation proofs: a pytest plugin that applies one mutation by monkeypatch.

No source file is touched. The mutation named by X17_MUTATION is applied in
pytest_configure, by exec of a string-mutated copy of the function's own source into the
module's namespace, or by a wrapper. Run one process at a time (-p no:xdist).
"""

from __future__ import annotations

import inspect
import os
import textwrap
from dataclasses import replace

import numpy as np


def _mutate_method(owner, name, old, new, module):
    source = inspect.getsource(getattr(owner, name))
    if source.count(old) != 1:
        raise RuntimeError(f"mutation anchor not unique in {name}: {source.count(old)}")
    source = textwrap.dedent(source.replace(old, new))
    namespace: dict = {}
    exec("from __future__ import annotations\n" + source, vars(module), namespace)
    setattr(owner, name, namespace[name])


def _mutate_function(module, name, old, new):
    source = textwrap.dedent(inspect.getsource(getattr(module, name)))
    if source.count(old) != 1:
        raise RuntimeError(f"mutation anchor not unique in {name}: {source.count(old)}")
    namespace: dict = {}
    exec("from __future__ import annotations\n" + source.replace(old, new), vars(module), namespace)
    setattr(module, name, namespace[name])


def pytest_configure(config):
    mutation = os.environ.get("X17_MUTATION", "")
    if not mutation:
        return
    from cleverly.estimators import ctmle as ctmle_module
    from cleverly.estimators import targeting as targeting_module
    from cleverly.estimators.ctmle import CTMLE
    from cleverly.targets import builtin

    if mutation == "swap_columns":
        _mutate_method(
            CTMLE,
            "_outcome_adaptive_nuisances",
            "design = base.outcome.arms[arm][:, None]",
            "design = base.outcome.arms[arms[(list(arms).index(arm) + 1) % len(arms)]][:, None]",
            ctmle_module,
        )
    elif mutation == "block_diagonal":
        _mutate_function(
            builtin,
            "_difference_against_reference",
            "ctx.means[arm].influence_curve - reference.influence_curve,",
            "ctx.means[arm].influence_curve"
            " - np.random.default_rng(0).permutation(reference.influence_curve),",
        )
    elif mutation == "shared_coefficient":
        original = targeting_module.solve_fluctuation
        from cleverly.fluctuation.submodel import Submodel

        def collapsed(scaled, initial, submodel, weights, observed=None, **kwargs):
            if submodel.group != "mean" or submodel.dim < 2:
                return original(scaled, initial, submodel, weights, observed, **kwargs)
            one = Submodel(
                submodel.observed.sum(axis=1, keepdims=True),
                {arm: values.sum(axis=1, keepdims=True) for arm, values in submodel.arms.items()},
                ("h",),
                "mean",
                {arm: 0 for arm in submodel.arms},
            )
            fit = original(scaled, initial, one, weights, observed, **kwargs)
            k = submodel.dim
            return replace(
                fit,
                epsilon=np.repeat(fit.epsilon, k),
                score=np.repeat(fit.score, k),
                names=submodel.names,
            )

        targeting_module.solve_fluctuation = collapsed
    elif mutation == "complement_simplex":
        _mutate_method(
            CTMLE,
            "_outcome_adaptive_nuisances",
            "propensity = Propensity(propensity_values, arms, simplex=False)",
            "propensity = (Propensity(np.column_stack([1.0 - propensity_values[:, 1],"
            " propensity_values[:, 1]]), arms) if len(arms) == 2 else"
            " Propensity(propensity_values, arms, simplex=False))",
            ctmle_module,
        )
    elif mutation == "observed_design":
        _mutate_method(
            CTMLE,
            "_outcome_adaptive_nuisances",
            "design = base.outcome.arms[arm][:, None]",
            "design = base.outcome.observed[:, None]",
            ctmle_module,
        )
    elif mutation == "stitched_global":
        _mutate_method(
            CTMLE,
            "_cross_fit_outcome_adaptive",
            "generated = np.column_stack([by_arm[arm] for arm in arms])",
            "generated = np.column_stack([base.outcome.arms[arm] for arm in arms])",
            ctmle_module,
        )
    elif mutation == "eif_curve":
        _mutate_method(
            CTMLE,
            "_outcome_adaptive_nuisances",
            "if base.folds.is_single and per_arm:",
            "if False:",
            ctmle_module,
        )
    elif mutation == "ignore_flag":
        _mutate_function(
            ctmle_module,
            "per_arm_design_admits",
            "OAT_PER_ARM_INFERENTIAL\n        and ",
            "",
        )
    elif mutation == "drop_weights":
        _mutate_method(
            CTMLE,
            "_outcome_adaptive_nuisances",
            "(data.treatment == arm).astype(float),\n                    data.weights,",
            "(data.treatment == arm).astype(float),\n                    np.ones(data.n),",
            ctmle_module,
        )
    else:
        raise RuntimeError(f"unknown mutation {mutation!r}")
    print(f"[x17] applied mutation {mutation}")
