"""The gated designs of the study with the constant treatment model, and other T12 designs.

Run from the repository root:  PYTHONPATH=. python constant_propensity.py CASE DRAWS [FIRST_SEED]
CASE is a design of the study (`j40` to `j110`), or `j149` with 40 of 149 clusters treated. A suffix
`_const` replaces the logistic treatment model by the observed share. The outcome keeps 3 columns.
Prints the SE ratio with a 99% bootstrap interval, the coverage and the supported share by target.
"""
import dataclasses
import json
import sys

import numpy as np

from tests.studies import _design_width_clusters_law as law

name, draws = sys.argv[1], int(sys.argv[2])
first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
base = name.removesuffix("_const")
designs = {**law.EDGE, "j149": law.ClusterDesign("whole", 149, 20, ("fixed", 40))}
design = designs[base]
if name.endswith("_const"):
    design = dataclasses.replace(design, mechanism="prior")
rows = []
for seed in range(first, first + draws):
    result = law.fit(design, law.draw(design, 34_290_000 + seed))
    for target in law.TARGETS:
        value, truth = law.reading(result[target], target)
        low, high = result[target].ci
        rows.append((value - truth, result[target].std_error, low <= law.TRUTH[target] <= high,
                     result[target].support.label == "supported"))
table = np.array(rows, dtype=float).reshape(draws, len(law.TARGETS), 4)
out = {"case": name, "draws": draws}
rng = np.random.default_rng(1)
picks = [rng.integers(draws, size=draws) for _ in range(1000)]
for k, target in enumerate(law.TARGETS):
    error, se, covered, ok = table[:, k].T
    ratios = [se[i].mean() / error[i].std(ddof=1) for i in picks]
    out[target] = {
        "se_ratio": round(se.mean() / error.std(ddof=1), 4),
        "interval_99": [round(float(q), 3) for q in np.quantile(ratios, [0.005, 0.995])],
        "coverage": round(covered.mean(), 4),
        "mc_se": round((covered.mean() * (1 - covered.mean()) / draws) ** 0.5, 4),
        "supported": round(ok.mean(), 4),
    }
print(json.dumps(out))
