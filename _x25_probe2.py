"""X25 planning probe 2: make_longitudinal (no L2 sharing) plus a marginal-preserving
cluster component on Y, keyed by A1 (two independent Rademacher latents per cluster).

Y ~ Bernoulli(p + delta * u_{j, A1} * min(p, 1 - p)), so E_u[P(Y=1 | history)] = p and the
regimen truths of make_longitudinal hold exactly.

Usage: python _x25_probe2.py <sizes: equal10|equal20|unequal> <J> <delta> <reps> [row_folds|in_sample]
"""

from __future__ import annotations

import sys
import time

import numpy as np
from scipy.stats import t as student_t

import cleverly
from cleverly.datasets import make_longitudinal
from cleverly.datasets.longitudinal import _outcome_probability
from cleverly.learners.crossfit import random_partition
from cleverly.longitudinal import LTMLE
from tests.studies import canonical_ltmle_crossfit as base

assert "beta-x25" in cleverly.__file__, cleverly.__file__

sizes_kind, J, delta, reps = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
mode = sys.argv[5] if len(sys.argv) > 5 else "cross_fit"

LTMLE._refuse_cross_fitted_design = lambda self, data: None  # type: ignore[method-assign]
if mode == "row_folds":

    def _row_folds(self, data):
        return random_partition(data.n, self.n_folds, cluster=None, seed=int(self.random_state))

    LTMLE._folds = _row_folds  # type: ignore[method-assign]


def draw(seed: int):
    rng = np.random.default_rng([seed, 7])
    if sizes_kind.startswith("equal"):
        m = int(sizes_kind[5:])
        sizes = np.full(J, m)
    elif sizes_kind == "unequal40":
        sizes = rng.integers(10, 71, size=J)  # Uniform{10..70}, mean 40
    else:
        sizes = rng.integers(2, 19, size=J)  # Uniform{2..18}, mean 10
    n = int(sizes.sum())
    frame, truth = make_longitudinal(n=n, seed=seed, censoring=True, backend="pandas")
    ids = np.repeat(np.arange(J), sizes)
    u = rng.choice([-1.0, 1.0], size=(J, 2))
    a1 = frame["A1"].to_numpy()
    p = _outcome_probability(
        frame["W1"].to_numpy(),
        frame["W2"].to_numpy(),
        np.nan_to_num(frame["L2"].to_numpy()),
        a1,
        np.nan_to_num(frame["A2"].to_numpy()),
    )
    shift = delta * u[ids, a1.astype(int)] * np.minimum(p, 1.0 - p)
    y = rng.binomial(1, p + shift).astype(float)
    observed = frame["Y"].notna().to_numpy()
    frame["Y"] = np.where(observed, y, np.nan)
    frame["id"] = ids.astype(float)
    return frame, truth


names = ["ey_regimen[always]", "ate_regimen[always vs never]"]
rows = {k: [] for k in names}
start = time.time()
status = None
for r in range(reps):
    frame, truth = draw(5000 + r)
    est = LTMLE(
        base.REGIMENS,
        reference=base.REFERENCE,
        outcome_learner=base.QuasiBinomialGLM(),
        pseudo_learner=base.QuasiBinomialGLM(),
        treatment_learner=base.KnownLongitudinalMechanism("treatment"),
        censoring_learner=base.KnownLongitudinalMechanism("censoring"),
        n_folds=1 if mode == "in_sample" else 5,
        learner_folds=2,
        g_bounds=base.G_BOUNDS,
        simultaneous=False,
        max_iter=100,
        tol=1e-10,
        random_state=0,
    )
    try:
        res = est.fit(
            frame,
            outcome="Y",
            treatment=["A1", "A2"],
            baseline=["W1", "W2"],
            time_varying=[[], ["L2"]],
            censoring=["C1", "C2"],
            id="id",
        )
    except Exception as exc:  # noqa: BLE001
        print("FAIL", r, type(exc).__name__, str(exc)[:120])
        continue
    status = res.inference_status
    curves = res.influence_curves
    curves = curves() if callable(curves) else curves
    codes = res.data.cluster
    for k in names:
        e = res[k]
        ic = np.asarray(curves[k])
        n = len(ic)
        iid = float(np.std(ic, ddof=1) / np.sqrt(n))
        sums = np.bincount(codes, weights=ic)
        hand = float(np.sqrt(len(sums) * np.var(sums, ddof=1) / n**2))
        se = e.plugin_std_error if status != "influence_curve" else e.std_error
        rows[k].append((e.psi, se, iid, truth[k], hand))
print(f"{sizes_kind} J={J} delta={delta} reps={reps} mode={mode} status={status} {time.time()-start:.1f}s")
crit_t = student_t.ppf(0.975, J - 2)
for k in names:
    a = np.array(rows[k])
    sd = a[:, 0].std(ddof=1)
    z = 1.959963984540054
    err = np.abs(a[:, 0] - a[:, 3])
    print(
        f"{k}: R={len(a)} bias/sd={np.mean(a[:,0]-a[:,3])/sd:+.3f} cluster SE/SD={a[:,1].mean()/sd:.3f} "
        f"iid SE/SD={a[:,2].mean()/sd:.3f} cov_cluster_z={np.mean(err <= z*a[:,1]):.3f} "
        f"cov_cluster_t={np.mean(err <= crit_t*a[:,1]):.3f} cov_iid={np.mean(err <= z*a[:,2]):.3f} "
        f"max|se-hand|={np.max(np.abs(a[:,1]-a[:,4])):.2e}"
    )
