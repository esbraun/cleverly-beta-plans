"""X17 implementation review: mutation probes of the cross-fitted per-arm branch.

Applied in pytest_configure by monkeypatch (exec of a string-mutated copy, or a wrapper).
No source file is touched. Select with X17R_MUTATION.
"""

from __future__ import annotations

import inspect
import os
import textwrap

import numpy as np


def _mutate_method(owner, name, old, new, module):
    source = inspect.getsource(getattr(owner, name))
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"anchor not unique in {name}: {count}")
    source = textwrap.dedent(source.replace(old, new))
    namespace: dict = {}
    exec("from __future__ import annotations\n" + source, vars(module), namespace)
    setattr(owner, name, namespace[name])


def pytest_configure(config):
    mutation = os.environ.get("X17R_MUTATION", "")
    if not mutation:
        return
    from cleverly.estimators import ctmle as ctmle_module
    from cleverly.estimators.ctmle import CTMLE

    if mutation == "cv_swap":
        _mutate_method(
            CTMLE,
            "_cross_fit_outcome_adaptive",
            "for j, arm in enumerate(arms):",
            "for j, arm in [((i + 1) % len(arms), a) for i, a in enumerate(arms)]:",
            ctmle_module,
        )
    elif mutation == "cv_drop_weights":
        original = ctmle_module.fit_on_rows

        def unweighted(learner, design, target, weights, rows, *args, **kwargs):
            if np.asarray(design).ndim == 2 and np.asarray(design).shape[1] == 1:
                weights = np.ones_like(np.asarray(weights, dtype=float))
            return original(learner, design, target, weights, rows, *args, **kwargs)

        ctmle_module.fit_on_rows = unweighted
    elif mutation == "cv_all_columns":
        _mutate_method(
            CTMLE,
            "_cross_fit_outcome_adaptive",
            "generated[test][:, [j]]",
            "generated[test][:, [0]]",
            ctmle_module,
        )
    else:
        raise RuntimeError(f"unknown mutation {mutation!r}")
    print(f"[x17r] applied mutation {mutation}")
