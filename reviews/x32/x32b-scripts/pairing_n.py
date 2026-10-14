"""Declared n for the SDR pairing: expected unseen-cell fits over the run <= 0.01."""
import sys; sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np
from tests.studies import ltmle_repeated_law as L
P = L.BINARY.paths; p = P["p"].to_numpy()
masses = []
for plan in ("never", "always", L.RULE):
    for t in (2, 3):
        fol = L.followed_mask(P, plan, t)
        g = P[fol].assign(p=p[fol]).groupby([f"Y{s}" for s in range(1, t)])["p"].sum()
        if t == 3: print(plan, g.round(4).to_dict())
        masses += list(g.to_numpy())
masses = np.array(masses)
R = 2_400
for n in range(6_000, 20_001, 1_000):
    # one-fold: one fit on n rows; five folds: five fits on 4n/5 rows (both sides fit the same rows)
    e = R * (np.sum((1 - masses) ** n) + 5 * np.sum((1 - masses) ** (0.8 * n)))
    print(n, f"{e:.3g}")
