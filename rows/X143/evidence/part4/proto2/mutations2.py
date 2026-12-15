"""Deliberate mutations of the rev-2 engine: the largest relative deviation of the point from
main's engine per group of stacks (W12 at the law, W12 0.1 off the law, W10 random, W10
clustered, the null-direction stacks).  Also prints rho_0 . N for the training-only null family."""
import sys
import numpy as np
import os
if os.environ.get('ENGINE') == '3':
    import blockstack3 as blockstack2
    from blockstack3 import BlockStack3 as BlockStack2
else:
    import blockstack2
    from blockstack2 import BlockStack2
import tests.unit.test_omitted_variable_plugin_second_order as t
from compare2 import rebuild, null_stacks

nulls = null_stacks()
groups = {
    "W12 laws": [d.stack(t.LAW_ROWS) for d, _, _ in t.W12.values()],
    "W12 off-law": [d.stack(1000, theta=d.theta() + 0.1) for d, _, _ in t.W12.values() if not d.known],
    "W10 random": [t._random_stack(*c) for c in t.W10_CASES],
    "W10 clustered": [t._random_stack(*c, cluster=True) for c in t.W10_CASES],
    "null": list(nulls.values()),
}
refs = {name: [s.bias().point for s in stacks] for name, stacks in groups.items()}
# the training-only null family: rho_0 has a component on fold 0's null vector
eng = rebuild(nulls["null train-only ATE"], block=7); eng.bias()
fold0 = nulls["null train-only ATE"].folds[0]
N = fold0.null[:, 0]
rho = eng.acc[0].rho
print(f"train-only null, fold 0: |rho_0 . N| / |rho_0| = {abs(float(rho @ N)) / np.linalg.norm(rho):.2f}")
muts = [None, "drop-rho", "drop-Vkp", "wrong-fold-V", "drop-theta-curvature", "drop-own-t",
        "rows-not-units", "no-strata-centring", "no-strata-centring-nu", "e-term", "alpha-pp",
        "alpha-p-sq", "b-p-cross", "pen-bracket", "gog-once", "q-nup-sign", "penalty-out-of-J",
        "no-minus-Pi", "rho-Q", "with-minus-Pi", "drop-last-block"]
if os.environ.get("ENGINE") == "3":
    muts = [m for m in muts if m not in ("no-minus-Pi", "rho-Q")]
print()
print(f"{'mutation':22s}" + "".join(f"{g:>15s}" for g in groups))
for mutation in muts:
    BlockStack2.MUTATION = mutation
    blockstack2.GOG = 1.0 if mutation == "gog-once" else 2.0
    cells = []
    for name, stacks in groups.items():
        dev = max(abs(rebuild(s, block=5).bias()[0] - r) / abs(r) for s, r in zip(stacks, refs[name]))
        cells.append(f"{dev:15.1e}")
    print(f"{str(mutation):22s}" + "".join(cells), flush=True)
BlockStack2.MUTATION = None
