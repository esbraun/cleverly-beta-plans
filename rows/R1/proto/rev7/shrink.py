"""Is the direct SE shortfall the representer's shrinkage? (R1 plan rev 7, 5.1.)

Per draw and arm, the ratio of the fitted representer's conditional-variance-weighted norm to
the true one's, E[alpha-hat^2 Q(1-Q) | arm]^(1/2) / E[alpha_0^2 Q(1-Q) | arm]^(1/2), on the
law's quadrature grid and averaged over the ten folds. A ratio below 1 shrinks the residual part
of the influence-curve variance by its square.

    shrink.py LAW N ARM R     # LAW in WO, NA, DL; ARM a riesz_study_tools outcome key or flex
"""

from __future__ import annotations

import sys

import numpy as np

from tests.studies import _riesz_laws as L
from tests.studies import riesz_study_tools as T

LAWS = {"WO": L.overlap_law("moderate"), "NA": L.NA, "DL": L.DL_POINT}

law = LAWS[sys.argv[1]]
n, outcome, reps = int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
grid = L.arm_grid(law)
parts = L.arm_parts(law, grid)
out = {1: [], 0: []}
for r in range(reps):
    frame = law.draw(n, 79_000_000 + r)
    res = T.fit_arm(T.Arm("D", outcome, "direct"), frame, r, estimands=("ate",))
    direct = T._stage(res)
    for a in (1, 0):
        w = grid.weight * parts["fit"][a] * parts["q"][a] * (1 - parts["q"][a])
        true = np.sqrt(np.sum(w * parts["alpha"][a] ** 2))
        fits = [T.fold_alpha(direct, k, float(a), grid.history) for k in range(10)]
        out[a].append(np.mean([np.sqrt(np.sum(w * f**2)) / true for f in fits]))
for a in (1, 0):
    v = np.array(out[a])
    print(f"{sys.argv[1]} n={n} {outcome} arm {a}: norm ratio {v.mean():.4f} (sd {v.std(ddof=1):.4f}, R={reps}); variance ratio {np.mean(v**2):.4f}")
