"""Post-run review diagnostic for S1's halve calibration cell (SE ratio 1.0429).

Chance or structure?  The same fit as the registered cell (study.fit on the halve pair,
both_correct, n = 2,000), on a FRESH seed stream that the study never reads.  A diagnostic
only: it cannot change the verdict.  Usage: python _x12_postrun_halve_probe.py <reps> <jobs>
Not committed.
"""

import json
import sys
import time
import warnings

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT + "/src", WT]
warnings.simplefilter("ignore")

import numpy as np  # noqa: E402
from joblib import Parallel, delayed  # noqa: E402

N = 2_000
BASE_SEED = 777_000_000  # disjoint from stream_seed hashes in practice; diagnostic only


def one(k: int) -> tuple[float, float]:
    import warnings

    warnings.simplefilter("ignore")
    import cleverly
    from tests.studies import canonical_policy_point_mtp as study
    from tests.studies import policy_point_mtp_properties as p

    assert cleverly.__file__.replace("\\", "/").startswith(WT)
    result = study.fit(study.sample(N, BASE_SEED + k), chosen=p._pair("halve below 3"))
    estimate = result[p.HALVE]
    return float(estimate.psi), float(estimate.std_error)


if __name__ == "__main__":
    reps, jobs = int(sys.argv[1]), int(sys.argv[2])
    from tests.studies import canonical_policy_point_mtp as study
    from tests.studies import policy_point_mtp_properties as p

    start = time.time()
    rows = Parallel(n_jobs=jobs)(delayed(one)(k) for k in range(reps))
    est = np.array([r[0] for r in rows])
    se = np.array([r[1] for r in rows])
    bound = p.EFFICIENCY_SD["halve"] / np.sqrt(N)
    rng = np.random.default_rng(1)
    boots = []
    for _ in range(2000):
        i = rng.integers(0, reps, reps)
        boots.append(se[i].mean() / est[i].std(ddof=1))
    lo, hi = np.quantile(boots, [0.005, 0.995])
    truth = float(study.TRUTH[p.HALVE])
    covered = np.mean(np.abs(est - truth) <= 1.959963984540054 * se)
    print(
        json.dumps(
            {
                "reps": reps,
                "seconds": round(time.time() - start, 1),
                "se_ratio": float(se.mean() / est.std(ddof=1)),
                "se_ratio_99": [float(lo), float(hi)],
                "empirical_over_bound": float(est.std(ddof=1) / bound),
                "reported_over_bound": float(se.mean() / bound),
                "coverage": float(covered),
                "bias": float(est.mean() - truth),
            },
            indent=1,
        )
    )
