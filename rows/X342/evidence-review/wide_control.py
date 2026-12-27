"""The wide control of the study beside fits that differ from it in one thing at a time.

Run from the repository root:  PYTHONPATH=. python wide_control.py CASE DRAWS [FIRST_SEED]
Prints the SE ratio of the ATE with a 99% bootstrap interval, and its coverage.
"""
import dataclasses
import json
import sys

import numpy as np

from tests.studies import _design_width_clusters_law as law

WIDE, EDGE = law.WIDE["j68_wide"], law.EDGE["j68"]
CASES = {
    "wide": WIDE,  # 21 columns, constant propensity, one draw: the committed control
    "narrow_matched": dataclasses.replace(WIDE, covariates=2),  # only the width differs from it
    "wide_edge": dataclasses.replace(EDGE, covariates=20),  # only the width differs from j68
    "wide_logit": dataclasses.replace(WIDE, mechanism="logit"),  # only the propensity differs
    "wide_redraw": dataclasses.replace(WIDE, conditioned=True),  # only the redraws differ
    "edge": EDGE,  # j68: 3 columns, logistic propensity, redraws
}
name, draws = sys.argv[1], int(sys.argv[2])
first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
rows = []
for seed in range(first, first + draws):
    item = law.fit(CASES[name], law.draw(CASES[name], 34_250_000 + seed))["ate"]
    low, high = item.ci
    rows.append((item.psi - 0.1, item.std_error, low <= 0.1 <= high))
error, se, covered = np.array(rows, dtype=float).T
rng = np.random.default_rng(1)
picks = (rng.integers(draws, size=draws) for _ in range(2000))
ratios = [se[i].mean() / error[i].std(ddof=1) for i in picks]
print(json.dumps({
    "case": name, "draws": draws, "coverage": round(covered.mean(), 4),
    "coverage_mc_se": round((covered.mean() * (1 - covered.mean()) / draws) ** 0.5, 4),
    "se_ratio": round(se.mean() / error.std(ddof=1), 4),
    "interval_99": [round(float(q), 4) for q in np.quantile(ratios, [0.005, 0.995])],
}))
