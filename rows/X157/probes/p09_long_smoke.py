"""X157 C2 smoke for longitudinal IPSI at 5 nodes (alarm rule of plan section 2).

n = 2000, 150 replicates, in sample (n_folds=1) and 5 folds, delta in {0.5, 1, 2},
correct logistic mechanism, linear pseudo-regressions (IPSI is singly robust in pi).
Also complete-data delta = 1 identity against the sample mean. JSON lines to argv[1].
"""
import sys, os, json, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from joblib import Parallel, delayed
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly as cv
from cleverly.interventions import Incremental
import _longlaw as law

T = 5
DELTAS = (0.5, 1.0, 2.0)

def one(rep, split, n):
    f = law.sample(n, T, seed=50_000 + rep)
    kw = dict(treatment_learner=LogisticRegression(C=1e6, max_iter=1000), outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
              pseudo_learner=LinearRegression(), random_state=rep)
    kw.update({"cross_fit": False} if split == "in_sample" else {"n_folds": 5})
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = cv.CausalStudy(f, design=cv.LongitudinalTreatment(**law.design(T))).estimate(
                cv.IncrementalMean([Incremental(d) for d in DELTAS]), method="ipsi", **kw)
    except Exception as x:
        return {"rep": rep, "split": split, "error": f"{type(x).__name__}: {x}"[:300]}
    cells = {}
    for d in DELTAS:
        name = "natural course" if d == 1.0 else f"odds x{d:g}"
        e = r.estimates[f"ey_regimen[{name}]"]
        cells[f"{d:g}"] = dict(psi=float(e.psi), se=float(e.std_error), lo=float(e.ci[0]), hi=float(e.ci[1]), label=e.support.label)
    return {"rep": rep, "split": split, "mean_y": float(f.Y.mean()), "cells": cells}

if __name__ == "__main__":
    n = int(os.environ.get("N", 2000)); reps = int(os.environ.get("REPS", 150))
    with open(sys.argv[1], "w") as fh:
        fh.write(json.dumps({"population_truth": {f"{d:g}": law.tilt_truth(d, T)[0] for d in DELTAS}}) + "\n"); fh.flush()
        for split in ("in_sample", "folds5"):
            for row in Parallel(n_jobs=4)(delayed(one)(rep, split, n) for rep in range(reps)):
                fh.write(json.dumps(row) + "\n")
            fh.flush()
