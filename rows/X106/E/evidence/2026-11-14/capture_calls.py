"""Capture the select_working_model calls of one public fit, and count solver fallbacks.

Builds the same fixture as probe_e.py for --cell A|W|P|D (a line-for-line copy of probe_e.py's
fixture code; keep the two in step), pickles every select_working_model argument tuple to
--out, and records how many times the lasso fell back to coordinate descent. Diagnostic only:
the counting wrapper is never present in a timed run.

Usage: PYTHONPATH=<worktree>/src python capture_calls.py --cell D --n 100000 --out calls.pkl
"""

import argparse
import json
import pickle

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

import cleverly.estimators.atmle as atmle
from cleverly import AdaptiveTMLEMethod, CausalStudy, TrialATE, TrialWithExternalData
from cleverly.learners import GLM

parser = argparse.ArgumentParser()
parser.add_argument("--cell", choices=["A", "W", "P", "D"], required=True)
parser.add_argument("--n", type=int, required=True)
parser.add_argument("--out", required=True)
args = parser.parse_args()

# The fixture of probe_e.py, line for line.
n = args.n
rng = np.random.default_rng(20261114)
p = {"W": 8, "D": 5}.get(args.cell, 4)
w = rng.normal(size=(n, 4))
treatment = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
intercept = -4.0 if args.cell == "D" else -0.4
y = rng.binomial(1, expit(intercept + 0.5 * treatment + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
names = [f"W{j + 1}" for j in range(p)]
frame = pd.DataFrame(w, columns=names[:4])
frame["A"] = treatment
frame["Y"] = y
frame["S"] = rng.binomial(1, 0.4, size=n)
if args.cell == "D":
    frame["W5"] = w[:, 0] + 0.01 * rng.normal(size=n)
if p == 8:
    extra = rng.normal(size=(n, 4))
    for j in range(4):
        frame[f"W{j + 5}"] = extra[:, j]
design = TrialWithExternalData(outcome="Y", treatment="A", adjustment=names, source="S")
effect = CausalStudy(frame, design=design).identify(TrialATE(population="trial"))
method = AdaptiveTMLEMethod(form="pooled") if args.cell == "P" else "atmle"

calls, fallbacks, lasso_calls = [], [0], [0]
select, descent, lasso = atmle.select_working_model, atmle._coordinate_descent, atmle._lasso


def capture(*call):
    calls.append(call)
    return select(*call)


def counted_descent(*a):
    fallbacks[0] += 1
    return descent(*a)


def counted_lasso(*a):
    lasso_calls[0] += 1
    return lasso(*a)


atmle.select_working_model, atmle._coordinate_descent, atmle._lasso = capture, counted_descent, counted_lasso
refusal = None
try:
    effect.estimate(method, outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261114)
except Exception as error:  # recorded, not hidden
    refusal = f"{type(error).__name__}: {error}"
with open(args.out, "wb") as handle:
    pickle.dump(calls, handle)
print(json.dumps({"cell": args.cell, "n": n, "calls": len(calls), "shapes": [list(c[0].shape) for c in calls],
                  "lasso_calls": lasso_calls[0], "coordinate_descent_fallbacks": fallbacks[0], "events": int(y.sum()), "refusal": refusal}))
