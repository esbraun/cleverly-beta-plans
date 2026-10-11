"""X24 redesign probe: separation in pilot SDs and the iid-control SE ratio, per law variant.

Usage: python _x24_redesign_probe.py effect_modifier delta gamma [draws]
Stacked CV-TMLE, 5 grouped folds, exact propensity, J = 200, seed 20261012 (as the pilot).
"""

import sys
import time
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.inference import influence_variance
from tests.conftest import OracleTreatment
from tests.studies import clustered_unequal_laws as L

warnings.simplefilter("ignore")


class Law:
    @staticmethod
    def propensity(x):
        return L.informative_propensity(x[:, 0], x[:, 1])


k, delta, gamma = (float(v) for v in sys.argv[1:4])
draws = int(sys.argv[4]) if len(sys.argv) > 4 else 200
truth = L.informative_truth(delta, gamma, k)
rng = np.random.default_rng([20261012, int(round(gamma * 100)) + 1000, int(round(delta * 100)), int(k)])
points, robust, iid = [], [], []
start = time.time()
for _ in range(draws):
    frame = L.draw_informative(200, rng, delta=delta, gamma=gamma, effect_modifier=k)
    estimate = (
        TMLE(
            outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
            treatment_learner=OracleTreatment(Law()),
            cross_fit=True,
            n_folds=5,
            estimands=("ate",),
            simultaneous=False,
            g_bounds=(1e-9, 1 - 1e-9),
            random_state=0,
        )
        .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster")
        .single()["ate"]
    )
    points.append(estimate.psi)
    robust.append(estimate.std_error)
    iid.append(np.sqrt(influence_variance(estimate.influence_curve)))
sd = float(np.std(points, ddof=1))
gap = truth["ate"] - truth["ate_cluster"]
print(
    f"k={k} delta={delta} gamma={gamma} gap={gap:+.4f} sd={sd:.4f} gap/sd={abs(gap) / sd:.2f} "
    f"robust/sd={np.mean(robust) / sd:.3f} iid/sd={np.mean(iid) / sd:.3f} "
    f"bias/sd={(np.mean(points) - truth['ate']) / sd:+.3f} t={time.time() - start:.0f}s",
    flush=True,
)
