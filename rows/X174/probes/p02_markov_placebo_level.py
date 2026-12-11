"""X174 p02: longitudinal Markov placebo level smoke (tmle 4b50873d).

On make_longitudinal (2 nodes, censoring), each rep fits LTMLE and runs refute(placebo) with
the default 20 Markov draws. Under the placebo law the contrast is exactly 0, so the placebo
reading's p-value should be ~Uniform: rejection rate at 0.05 within the MC bound.
Also records the fields of one reading and the planned vs counted refits.
"""
from __future__ import annotations

import sys
import time
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
from cleverly.validation import refute

C = "ate_regimen[never vs always]"
COLS = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
            time_varying=[[], ["L2"]], censoring=["C1", "C2"])


def est(n_folds):
    return LTMLE({"always": 1, "never": 0}, n_folds=n_folds, random_state=3, simultaneous=False,
                 outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                 treatment_learner=LogisticRegression(max_iter=1000),
                 censoring_learner=LogisticRegression(max_iter=1000))


def main(reps, n, n_folds):
    ps, stats = [], []
    t0 = time.time()
    for s in range(reps):
        frame = make_longitudinal(n=n, seed=500 + s)[0]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = est(n_folds).fit(frame, **COLS)
            r = refute(res, estimand=C, tests=("placebo",), random_state=s)["placebo"]
        if s == 0:
            print("fields:", {k: getattr(r, k) for k in ("statistic", "statistic_pvalue", "passed", "rung", "expectation")})
            print("detail:", r.detail[:400])
        ps.append(r.statistic_pvalue)
        stats.append(r.statistic)
    ps = np.array(ps)
    se = np.sqrt(0.05 * 0.95 / reps)
    print(f"n={n} folds={n_folds} reps={reps}: reject@0.05={np.mean(ps < 0.05):.3f} "
          f"(bound 0.05+-{2*se:.3f}) reject@0.10={np.mean(ps < 0.10):.3f} "
          f"mean stat={np.mean(stats):.3f} sd stat={np.std(stats):.3f} wall {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
