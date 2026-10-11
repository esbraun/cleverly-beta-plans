"""X24 declared gamma pilot (plan 3.3): 200 draws, seed 20261012, J = 200, stacked ATE.

gamma is the smallest of {0.5, 1, 1.5, 2} with |ATE_I - ATE_C| >= 8 x the pilot empirical SD
of the stacked ATE. delta = 0.5. Truths from the exact 1-D reduction.

Usage: python _x24_gamma_pilot.py [delta] [gammas...]
"""

import sys
import time
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.estimators import TMLE
from tests.conftest import OracleTreatment
from tests.studies import clustered_unequal_laws as L

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from _x24_law_explore import truths  # noqa: E402

warnings.simplefilter("ignore")
print(cleverly.__file__)


class Law:
    @staticmethod
    def propensity(x):
        return L.informative_propensity(x[:, 0], x[:, 1])


delta = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
gammas = [float(g) for g in sys.argv[2:]] or [0.5, 1.0, 1.5, 2.0]
seed = 20261012
J = 200
for gamma in gammas:
    start = time.time()
    rng = np.random.default_rng([seed, int(round(gamma * 100)), int(round(delta * 100))])
    points = []
    for draw in range(200):
        frame = L.draw_informative(J, rng, delta=delta, gamma=gamma)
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
    sd = float(np.std(points, ddof=1))
    ate_i, ate_c = truths(delta, gamma)
    print(
        f"delta={delta} gamma={gamma} ATE_I={ate_i:.5f} ATE_C={ate_c:.5f} "
        f"gap={abs(ate_i - ate_c):.5f} sd={sd:.5f} gap/sd={abs(ate_i - ate_c) / sd:.2f} "
        f"mean={np.mean(points):.5f} time={time.time() - start:.0f}s",
        flush=True,
    )
