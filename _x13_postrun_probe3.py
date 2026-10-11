"""Post-run review probe 3: does A's weighted_t5 SE ratio reproduce on fresh draws?

Fresh seeds 9,400,000+, the study's own fit (in sample, cell means, weight 1 + W1/2) and
bound.  Prints the SE ratio, empirical and reported efficiency ratios, and coverage.
"""

from __future__ import annotations

import sys
import time
import warnings

import numpy as np

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from joblib import Parallel, delayed  # noqa: E402

from tests.studies import point_survival_properties as base  # noqa: E402

LABEL = "weighted_t5"
N = 2000
BOUND = base.EFFICIENCY_SD[LABEL]
TRUTH = base.TRUTHS[LABEL][base.ESTIMAND[LABEL]]


def one(seed: int) -> tuple[float, float]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        frame = base.draw(LABEL, N, seed)
        estimate = base.estimate_of(base.fit_label(LABEL, frame), LABEL)
    return float(estimate.psi), float(estimate.std_error)


reps = int(sys.argv[1])
start = time.time()
out = np.array(Parallel(n_jobs=2, batch_size=4)(delayed(one)(9_400_000 + r) for r in range(reps)))
psi, se = out[:, 0], out[:, 1]
sd = psi.std(ddof=1)
rel = 1.0 / np.sqrt(2.0 * (reps - 1))
print(
    f"reps {reps}: SE ratio {se.mean() / sd:.4f} (approx 99% half-width {2.576 * rel:.4f}); "
    f"empirical eff {sd * np.sqrt(N) / BOUND:.4f}; reported eff {se.mean() * np.sqrt(N) / BOUND:.4f}; "
    f"coverage {np.mean(np.abs(psi - TRUTH) <= 1.959964 * se):.4f}; bias {psi.mean() - TRUTH:+.5f}; "
    f"elapsed {time.time() - start:.0f}s",
    flush=True,
)
np.save(r"C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x13_postrun_probe3.npy", out)
