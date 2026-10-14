"""X46 review: is the repeat-stability spread ratio informative on law D with CellMeans?

One fixed law-D sample (n = 2,000), LTMLE five folds. Each trial draws three fold seeds the way
CrossFitPlan.seeds() spawns them, fits one-draw LTMLE at each seed, and records the median of the
three ATEs (the three-repeat report) and the first draw's ATE (the one-repeat control).
"""
import sys
import time
import warnings

import numpy as np

sys.path.insert(0, "/home/claude/cleverly-tmle")
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests import discrete_law_longitudinal as law  # noqa: E402
from tests.studies.canonical_ltmle_crossfit import G_BOUNDS  # noqa: E402
from tests.studies.ltmle_crossfit_properties import REFERENCE, REGIMENS, sample  # noqa: E402

warnings.simplefilter("ignore")
NAME = "ate_regimen[always vs never]"


def fit(frame, seed):
    return LTMLE(
        REGIMENS, reference=REFERENCE, outcome_learner=law.CellMeans(),
        pseudo_learner=law.CellMeans(), treatment_learner=law.CellMeans(),
        censoring_learner=law.CellMeans(), n_folds=5, learner_folds=2, g_bounds=G_BOUNDS,
        simultaneous=False, random_state=seed, max_iter=100, tol=1e-10,
    ).fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"],
          time_varying=[[], ["L2"]], censoring=["C1", "C2"])[NAME].psi


trials = int(sys.argv[1]) if len(sys.argv) > 1 else 150
frame = sample(law.PROBS, 2000, 4646)
t0 = time.time()
median3, first = [], []
for t in range(trials):
    state = np.random.SeedSequence(10_000 + t).generate_state(3)
    seeds = [int(v) % (2**31 - 1) for v in state]
    psis = [fit(frame, s) for s in seeds]
    median3.append(float(np.median(psis)))
    first.append(psis[0])
median3, first = np.asarray(median3), np.asarray(first)
ratio = median3.std(ddof=1) / first.std(ddof=1)
rng = np.random.default_rng(0)
boot = []
for _ in range(4000):
    i = rng.integers(0, trials, trials)
    boot.append(median3[i].std(ddof=1) / first[i].std(ddof=1))
lo, hi = np.quantile(boot, [0.005, 0.995])
print(f"trials {trials}: sd(single) {first.std(ddof=1):.5f} sd(median of 3) {median3.std(ddof=1):.5f} "
      f"ratio {ratio:.3f} 99% paired bootstrap [{lo:.3f}, {hi:.3f}] wall {time.time() - t0:.0f}s")
