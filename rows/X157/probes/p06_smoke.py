"""X157 C2 Monte Carlo smoke (alarm rule of plan section 2): coverage < 0.90 or |bias| > 4 MC SE and > 0.1 SD.

Cells: binary A/Y, correct logistic learners (main terms + interaction for Q), in sample,
n = 2000, 200 replicates, delta in {0.5, 2, 20, 1000}, overlap 1 and 3 (weak).
Writes JSON lines to the path given as argv[1].
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from _common import *
from joblib import Parallel, delayed
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline

DELTAS = (0.5, 2.0, 20.0, 1000.0)

def qlearner():
    return make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), LogisticRegression(C=1e6, max_iter=2000))

def one(rep, overlap, n):
    f, g, Q = point_law(n, seed=10_000 + rep, overlap=overlap)
    # population truth over fresh draws is computed separately; here use sample-covariate truth
    tilts = [Incremental(1.0)] + [Incremental(d, name=f"d{d:g}") for d in DELTAS]
    try:
        r = fit(f, tilts, outcome_learner=qlearner())
    except Exception as x:
        return {"rep": rep, "overlap": overlap, "error": f"{type(x).__name__}: {x}"[:300]}
    rows = {}
    for d in DELTAS:
        e = r.estimates[f"ey_ipsi[d{d:g}]"]
        rows[f"{d:g}"] = dict(psi=float(e.psi), se=float(e.std_error), lo=float(e.ci[0]), hi=float(e.ci[1]),
                             sample_truth=truth(g, Q, (1.0, d)), label=e.support.label)
    return {"rep": rep, "overlap": overlap, "cells": rows}

if __name__ == "__main__":
    out = sys.argv[1]
    n = int(os.environ.get("N", 2000)); reps = int(os.environ.get("REPS", 200))
    # population truths
    pop = {}
    for ov in (1.0, 3.0):
        _, g, Q = point_law(1_000_000, seed=999, overlap=ov)
        pop[ov] = {f"{d:g}": truth(g, Q, (1.0, d)) for d in DELTAS}
    with open(out, "w") as fh:
        fh.write(json.dumps({"population_truth": {str(k): v for k, v in pop.items()}}) + "\n")
        for ov in (1.0, 3.0):
            res = Parallel(n_jobs=4)(delayed(one)(rep, ov, n) for rep in range(reps))
            for row in res:
                fh.write(json.dumps(row) + "\n")
            fh.flush()
