"""T5/R7: rank_exposures invariant to candidate order with fixed folds (exact)."""

import itertools

import numpy as np

from _common import exposures_frame, table, tmle
from cleverly import rank_exposures

frame = exposures_frame(n=800, m=4, seed=3, effects=[0.12, 0.10, 0.08, 0.0])
base = ("X0", "X1", "X2", "X3")
for cross_fit in (False, True):
    ref = None
    worst = {"psi": 0.0, "p": 0.0, "adj": 0.0}
    for perm in itertools.permutations(base):
        res = rank_exposures(frame, outcome="Y", candidates=perm, covariates=("W1", "W2"),
                             estimator=tmle(cross_fit=cross_fit))
        t = table(res).loc[list(base)]
        if ref is None:
            ref = t
            print(f"cross_fit={cross_fit} reference order {base}\n{t}")
            continue
        for k in worst:
            worst[k] = max(worst[k], float(np.max(np.abs(t[k].to_numpy() - ref[k].to_numpy()))))
    print(f"cross_fit={cross_fit}: max |diff| over 24 orders: {worst}")

# Isolate the null-draw effect: same fits, permuted candidates, adjust_for_other_candidates=False
for afo in (False,):
    ref = None
    worst = 0.0
    for perm in itertools.permutations(base):
        res = rank_exposures(frame, outcome="Y", candidates=perm, covariates=("W1", "W2"),
                             estimator=tmle(cross_fit=False), adjust_for_other_candidates=afo)
        t = table(res).loc[list(base)]
        if ref is None:
            ref = t
            continue
        worst = max(worst, float(np.max(np.abs(t["adj"].to_numpy() - ref["adj"].to_numpy()))))
        d_psi = float(np.max(np.abs(t["psi"].to_numpy() - ref["psi"].to_numpy())))
        assert d_psi == 0.0, d_psi
    print(f"adjust_for_other_candidates=False, in-sample: psi identical; max |adj diff| = {worst}")
