"""X25 plan review probe: the 3.3 latent on the last survival node only.

Single process. Patches the cluster refusal off in memory. Reports iid and cluster SE over the
empirical SD for the t=2 risk contrast, and counts failures.

Usage: python _x25_review_survival_probe.py <J> <m> <delta> <reps>
"""

from __future__ import annotations

import sys
import time

import numpy as np

import cleverly
from cleverly.datasets import make_longitudinal_survival
from cleverly.datasets.longitudinal import _hazard_two
from cleverly.longitudinal import LTMLE
from tests.studies import canonical_ltmle_survival_crossfit as base
from tests.studies.canonical_ltmle_crossfit import KnownLongitudinalMechanism, QuasiBinomialGLM

assert "beta-x25" in cleverly.__file__, cleverly.__file__

J, m, delta, reps = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
LTMLE._refuse_cross_fitted_design = lambda self, data: None  # type: ignore[method-assign]


def draw(seed: int):
    rng = np.random.default_rng([seed, 7])
    n = J * m
    frame, truth = make_longitudinal_survival(n=n, seed=seed, censoring=True, backend="pandas")
    ids = np.repeat(np.arange(J), m)
    u = rng.choice([-1.0, 1.0], size=(J, 2))
    a1 = frame["A1"].to_numpy()
    y1 = frame["Y1"].to_numpy()
    c2 = frame["C2"].to_numpy()
    at_risk_observed = (y1 == 0.0) & (c2 == 1.0)
    h2 = _hazard_two(
        frame["W1"].to_numpy(),
        frame["W2"].to_numpy(),
        np.nan_to_num(frame["L2"].to_numpy()),
        a1,
        np.nan_to_num(frame["A2"].to_numpy()),
    )
    p = h2 + delta * u[ids, a1.astype(int)] * np.minimum(h2, 1.0 - h2)
    y2 = rng.binomial(1, p).astype(float)
    frame["Y2"] = np.where(at_risk_observed, y2, frame["Y2"].to_numpy())
    frame["id"] = ids.astype(float)
    return frame, truth


name = "ate_regimen[always vs never @ t=2]"
rows = []
fails = 0
start = time.time()
for r in range(reps):
    frame, truth = draw(int(sys.argv[5]) + r)
    try:
        res = LTMLE(
            base.REGIMENS,
            reference=base.REFERENCE,
            outcome_learner=QuasiBinomialGLM(),
            pseudo_learner=QuasiBinomialGLM(),
            treatment_learner=KnownLongitudinalMechanism("treatment"),
            censoring_learner=KnownLongitudinalMechanism("censoring"),
            n_folds=5,
            learner_folds=2,
            g_bounds=base.G_BOUNDS,
            simultaneous=False,
            max_iter=100,
            tol=1e-10,
            random_state=0,
        ).fit(
            frame,
            outcome=["Y1", "Y2"],
            treatment=["A1", "A2"],
            baseline=["W1", "W2"],
            time_varying=[[], ["L2"]],
            censoring=["C1", "C2"],
            id="id",
        )
    except Exception as exc:  # noqa: BLE001
        fails += 1
        print("FAIL", r, type(exc).__name__, str(exc)[:100])
        continue
    curves = res.influence_curves
    curves = curves() if callable(curves) else curves
    ic = np.asarray(curves[name])
    n = len(ic)
    e = res[name]
    se = e.std_error if res.inference_status == "influence_curve" else e.plugin_std_error
    rows.append((e.psi, se, float(np.std(ic, ddof=1) / np.sqrt(n)), truth[name]))
a = np.array(rows)
sd = a[:, 0].std(ddof=1)
z = 1.959963984540054
err = np.abs(a[:, 0] - a[:, 3])
print(
    f"J={J} m={m} delta={delta} R={len(a)} fails={fails} {time.time() - start:.0f}s "
    f"bias/sd={np.mean(a[:, 0] - a[:, 3]) / sd:+.3f} cluster SE/SD={a[:, 1].mean() / sd:.3f} "
    f"iid SE/SD={a[:, 2].mean() / sd:.3f} cov_cluster={np.mean(err <= z * a[:, 1]):.3f} "
    f"cov_iid={np.mean(err <= z * a[:, 2]):.3f}"
)
