"""Deliberate mutations of the block prototype: which comparison sees each one.

For each mutation, the largest relative deviation of the point bias from main's engine over
four groups of stacks: the W12 fixed designs at the law (symmetric folds, strata), the same
designs at coefficients 0.1 off the law (so each stratum's score mean is not zero), W10's random stacks
without clusters (asymmetric folds, ridge, weights), and W10's random stacks with clusters.
A mutation of a block that vanishes at the truth or by symmetry shows near zero on some group;
the plan's tests pair each mutation with the group that sees it.
"""
import numpy as np
from blockstack import BlockStack
import tests.unit.test_omitted_variable_plugin_second_order as t
from compare import rebuild

groups = {
    "W12 laws": [d.stack(t.LAW_ROWS) for d, _, _ in t.W12.values()],
    "W12 off-law": [d.stack(1000, theta=d.theta() + 0.1) for d, _, _ in t.W12.values()
                    if not d.known],
    "W10 random": [t._random_stack(*c) for c in t.W10_CASES],
    "W10 clustered": [t._random_stack(*c, cluster=True) for c in t.W10_CASES],
}
refs = {name: [s.bias().point for s in stacks] for name, stacks in groups.items()}
print(f"{'mutation':22s}" + "".join(f"{g:>16s}" for g in groups))
for mutation in [None, "drop-rho", "drop-Vkp", "wrong-fold-V", "drop-theta-curvature", "drop-own-t",
                 "rows-not-units", "no-strata-centring", "no-strata-centring-nu"]:
    BlockStack.MUTATION = mutation
    cells = []
    for name, stacks in groups.items():
        dev = max(abs(rebuild(s, block=5).bias()[0] - r) / abs(r) for s, r in zip(stacks, refs[name]))
        cells.append(f"{dev:16.1e}")
    print(f"{str(mutation):22s}" + "".join(cells), flush=True)
BlockStack.MUTATION = None
