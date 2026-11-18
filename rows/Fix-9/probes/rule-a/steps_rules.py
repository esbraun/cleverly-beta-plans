"""The two step rules side by side.  ``support``: the branch's (declared support only).
``current``: the rule before it, bounds from the fold's fitted training rows when no support
is declared.  ``observed_range(real)`` rebuilds the current rule on top of the branch's."""
import contextlib
import numpy as np
import cleverly.interventions.policy as policy_module

REAL = policy_module._policy_steps

def observed_range(real=REAL):
    def build(branches_by_fold, frame, n, bounds, observed, atoms=()):
        if bounds is not None:
            return real(branches_by_fold, frame, n, bounds, observed, atoms)
        natural = np.asarray(observed, dtype=float).reshape(-1)
        cache = {}
        def steps(dose, rows, fold, train):
            seen = natural[train]
            key = (float(seen.min()), float(seen.max()))
            if key not in cache:
                cache[key] = real(branches_by_fold, frame, n, (np.full(n, key[0]), np.full(n, key[1])), observed, atoms)
            return cache[key](dose, rows, fold, train)
        return steps
    return build

@contextlib.contextmanager
def rule(name):
    if name == "support":
        yield; return
    policy_module._policy_steps = observed_range()
    try:
        yield
    finally:
        policy_module._policy_steps = REAL
