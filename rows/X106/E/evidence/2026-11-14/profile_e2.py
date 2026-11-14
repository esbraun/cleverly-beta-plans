"""Profile one candidate fit of cell A or W at 100k for the E2 rule (plan section 2, E2).

Usage: PYTHONPATH=<candidate>/src python profile_e2.py --cell A|W --out profile.txt
Prints the share of the profiled fit's cumulative time spent in atmle._lasso.
"""

import argparse
import cProfile
import io
import json
import pstats

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly import CausalStudy, TrialATE, TrialWithExternalData
from cleverly.learners import GLM

parser = argparse.ArgumentParser()
parser.add_argument("--cell", choices=["A", "W"], required=True)
parser.add_argument("--out", required=True)
args = parser.parse_args()
n = 100_000
rng = np.random.default_rng(20261114)
p = 8 if args.cell == "W" else 4
w = rng.normal(size=(n, 4))
treatment = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
y = rng.binomial(1, expit(-0.4 + 0.5 * treatment + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
names = [f"W{j + 1}" for j in range(p)]
frame = pd.DataFrame(w, columns=names[:4])
frame["A"] = treatment
frame["Y"] = y
frame["S"] = rng.binomial(1, 0.4, size=n)
if p == 8:
    extra = rng.normal(size=(n, 4))
    for j in range(4):
        frame[f"W{j + 5}"] = extra[:, j]
effect = CausalStudy(frame, design=TrialWithExternalData(outcome="Y", treatment="A", adjustment=names, source="S")).identify(TrialATE(population="trial"))
profiler = cProfile.Profile()
profiler.enable()
effect.estimate("atmle", outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000), n_folds=3, random_state=20261114)
profiler.disable()
stats = pstats.Stats(profiler)
total = max(v[3] for v in stats.stats.values())
lasso = sum(v[3] for k, v in stats.stats.items() if k[2] == "_lasso" and k[0].endswith("atmle.py"))
text = io.StringIO()
pstats.Stats(profiler, stream=text).strip_dirs().sort_stats("cumulative").print_stats(40)
pstats.Stats(profiler, stream=text).strip_dirs().sort_stats("tottime").print_stats(25)
open(args.out, "w").write(text.getvalue())
print(json.dumps({"cell": args.cell, "profiled_total_s": total, "lasso_cumulative_s": lasso, "lasso_share": lasso / total, "e2_condition_met": lasso / total >= 0.20}))
