"""A bounded walk under ``iterate="best"`` can report an unsolved iterate after it has solved.

Run it in a cleverly-tmle checkout: ``PYTHONPATH=src python best_iterate.py``.
"""

import inspect

import numpy as np

from cleverly.fluctuation._score import StopContext
from cleverly.fluctuation.iterative import InitialFit, solve_fluctuation
from cleverly.fluctuation.submodel import Submodel

if "floor" in inspect.signature(solve_fluctuation).parameters:  # after X337
    from cleverly.utils.bounds import OutcomeFloor

    limit = {"floor": OutcomeFloor.fixed(0.9995)}
else:
    limit = {"alpha": 0.9995}

rng, n = np.random.default_rng(0), 400
group = rng.integers(0, 3, n)
rng.normal(size=n)
a = rng.binomial(1, 0.5, n).astype(float)
y = rng.binomial(1, 0.3, n).astype(float)
q = np.where((group == 2) & (a == 1), 0.004, 0.25)
cells = np.eye(3)[group]
arms = {1.0: 2 * cells, 0.0: 0 * cells}
for rule in ("relative", "scaled_var"):
    for iterate in ("last", "best"):
        fit = solve_fluctuation(
            y,
            InitialFit(q, {1.0: q, 0.0: q}),
            Submodel(2 * a[:, None] * cells, arms, tuple("abc"), "effect_modification", free_basis=True),
            np.ones(n),
            step_bound=0.5,
            max_iter=500,
            warn=False,
            stopping=rule,
            stop=None if rule == "relative" else StopContext(None, 1.0),
            iterate=iterate,
            **limit,
        )
        print(rule, iterate, fit.converged, fit.n_iter, fit.best_iterate, fit.failure, fit.rule_ratio)
