"""X25 planning probe: cross-fitted clustered LTMLE on make_longitudinal(cluster_size=m).

Patches the clustered refusal off, fits the canonical-ltmle-crossfit subject with id=,
and reports cluster SE / empirical SD and iid SE / empirical SD, plus coverage.
Usage: python _x25_probe.py <cluster_size> <reps> [row_folds]
"""

from __future__ import annotations

import sys
import time

import numpy as np

import cleverly
from cleverly.datasets import make_longitudinal
from cleverly.learners.crossfit import random_partition
from cleverly.longitudinal import LTMLE
from tests.studies import canonical_ltmle_crossfit as base

assert "beta-x25" in cleverly.__file__, cleverly.__file__

m = int(sys.argv[1])
reps = int(sys.argv[2])
row_folds = len(sys.argv) > 3 and sys.argv[3] == "row_folds"
n = 2000

LTMLE._refuse_cross_fitted_design = lambda self, data: None  # type: ignore[method-assign]
if row_folds:

    def _row_folds(self, data):  # mutation: split clusters across folds
        return random_partition(data.n, self.n_folds, cluster=None, seed=int(self.random_state))

    LTMLE._folds = _row_folds  # type: ignore[method-assign]

names = ["ey_regimen[always]", "ate_regimen[always vs never]"]
rows = {k: [] for k in names}
start = time.time()
for r in range(reps):
    frame, truth = make_longitudinal(n=n, seed=1000 + r, censoring=True, cluster_size=m)
    est = LTMLE(
        base.REGIMENS,
        reference=base.REFERENCE,
        outcome_learner=base.QuasiBinomialGLM(),
        pseudo_learner=base.QuasiBinomialGLM(),
        treatment_learner=base.KnownLongitudinalMechanism("treatment"),
        censoring_learner=base.KnownLongitudinalMechanism("censoring"),
        n_folds=5,
        learner_folds=2,
        g_bounds=base.G_BOUNDS,
        simultaneous=False,
        max_iter=100,
        tol=1e-10,
        random_state=0,
    )
    res = est.fit(
        frame,
        outcome="Y",
        treatment=["A1", "A2"],
        baseline=["W1", "W2"],
        time_varying=[[], ["L2"]],
        censoring=["C1", "C2"],
        id="id",
    )
    curves = res.influence_curves
    curves = curves() if callable(curves) else curves
    for k in names:
        e = res[k]
        ic = np.asarray(curves[k])
        iid = float(np.std(ic, ddof=1) / np.sqrt(len(ic)))
        rows[k].append((e.psi if hasattr(e, "psi") else e.estimate, e.std_error, iid, truth[k]))
print(f"m={m} reps={reps} row_folds={row_folds} status={res.inference_status} {time.time()-start:.1f}s")
for k in names:
    a = np.array(rows[k])
    sd = a[:, 0].std(ddof=1)
    z = 1.959963984540054
    cov_c = np.mean(np.abs(a[:, 0] - a[:, 3]) <= z * a[:, 1])
    cov_i = np.mean(np.abs(a[:, 0] - a[:, 3]) <= z * a[:, 2])
    print(
        f"{k}: bias/sd={np.mean(a[:,0]-a[:,3])/sd:+.3f} cluster SE/SD={a[:,1].mean()/sd:.3f} "
        f"iid SE/SD={a[:,2].mean()/sd:.3f} cov_cluster={cov_c:.3f} cov_iid={cov_i:.3f}"
    )
