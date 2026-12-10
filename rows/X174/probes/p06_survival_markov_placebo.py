"""X174 p06: Markov placebo level on a discrete survival panel, outside the calibrated cell.

The calibration study's L1 cell fits LTMLE with five folds on make_longitudinal_survival. This
smoke uses the same law and roles in sample (n_folds=1) and at n=500, and reads the placebo
p-value of the risk difference at t = 2 over the default 20 Markov draws.
"""
from __future__ import annotations

import sys
import time
import warnings

import numpy as np

from cleverly.datasets import make_longitudinal_survival
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
from cleverly.validation import refute

COLS = dict(outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W1", "W2"],
            time_varying=[[], ["L2"]], censoring=["C1", "C2"])


def main(reps, n):
    ps, stats = [], []
    t0 = time.time()
    for s in range(reps):
        frame = make_longitudinal_survival(n, seed=7000 + s)[0]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=1, random_state=3,
                        outcome_learner=GLM(),
                        pseudo_learner=GLM(),
                        treatment_learner=GLM(),
                        censoring_learner=GLM()).fit(frame, **COLS)
            names = list(res.keys())
            est = next(k for k in names if "vs" in str(k) and "2" in str(k)) if s == 0 else est
            r = refute(res, estimand=est, tests=("placebo",), random_state=s)["placebo"]
        if s == 0:
            print("estimands:", names, "-> reading", est)
            print("fields:", {k: getattr(r, k) for k in ("statistic", "statistic_pvalue", "passed", "rung", "expectation")})
        ps.append(r.statistic_pvalue)
        stats.append(r.statistic)
    ps = np.array(ps, dtype=float)
    se = np.sqrt(0.05 * 0.95 / reps)
    print(f"n={n} reps={reps}: reject@0.05={np.mean(ps < 0.05):.3f} (bound 0.05+-{2*se:.3f}) "
          f"reject@0.10={np.mean(ps < 0.10):.3f} mean stat={np.mean(stats):.3f} "
          f"sd stat={np.std(stats):.3f} wall {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
