"""X164 p02: SDR on a five-node repeated outcome, Monte Carlo smoke against the exact truth.

Usage: python p02_repeated5_smoke.py <reps> <n_folds> <out.csv>.  Plan C2 alarm rule: coverage
below 0.90 at nominal 0.95, or |bias| above 4 MC SE and above 0.1 outcome SD.  Learners:
logistic outcome, treatment and censoring (correct treatment model up to its [0.1, 0.9] clip),
linear pseudo-outcome regression.  An alarm is not a finding until a declared study confirms it.
"""
from __future__ import annotations

import sys
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _law5  # noqa: E402

N = 2000


def one(args):
    rep, n_folds = args
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly import Repeated
    from cleverly.longitudinal import SDR

    frame = _law5.draw(N, 1000 + rep)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = SDR({"always": 1, "never": 0}, reference="never", n_folds=n_folds,
                outcome_learner=LogisticRegression(max_iter=1000),
                pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
                censoring_learner=LogisticRegression(max_iter=1000),
                random_state=rep, simultaneous=False).fit(
            frame, outcome=Repeated([f"Y{t}" for t in range(1, 6)]), **_law5.roles())
    f = r.to_frame()
    f["rep"] = rep
    return f[["rep", "estimand", "psi", "std_err", "ci_lower", "ci_upper", "support"]]


if __name__ == "__main__":
    reps, n_folds, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    truth = _law5.truth()
    with Pool(4) as pool:
        frames = pool.map(one, [(r, n_folds) for r in range(reps)])
    d = pd.concat(frames)
    d["truth"] = d["estimand"].map(truth)
    d.to_csv(out, index=False)
    d["cover"] = (d.ci_lower <= d.truth) & (d.truth <= d.ci_upper)
    d["err"] = d.psi - d.truth
    s = d.groupby("estimand").agg(bias=("err", "mean"), sd=("psi", "std"), se=("std_err", "mean"),
                                  cover=("cover", "mean"), support=("support", "first"))
    s["mc_se"] = s.sd / np.sqrt(reps)
    s["alarm"] = (s.cover < 0.90) | ((s.bias.abs() > 4 * s.mc_se) & (s.bias.abs() > 0.1 * 0.45))
    print(s.round(4).to_string())
