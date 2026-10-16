"""Probe: (1) Newton ruled path step count when the initial fit meets the rule;
(2) rule_bound_se on stratified, multi-arm, missing-outcome arm rows vs c."""
import sys
import warnings
import numpy as np
import pandas as pd

sys.path.insert(0, "/tmp/claude-0/x22-review-wt")
from tests.conftest import linear_in_sample  # noqa: E402
from tests.unit.test_stopping_rule_engines import KINDS  # noqa: E402
from cleverly.estimators import TMLE  # noqa: E402
from cleverly.datasets import make_linear_ate  # noqa: E402
from cleverly.validation.score import score_check  # noqa: E402

warnings.simplefilter("ignore")

print("== (1) step counts, scaled_var, by algorithm")
for seed in range(0, 6):
    frame, _ = make_linear_ate(n=400, seed=seed)
    for extra in ({}, {"step_bound": 0.05}):
        res = TMLE(**linear_in_sample(stopping="scaled_var", **extra)).fit(
            frame, outcome="Y", treatment="A"
        ).single()
        fl = res.repeats[0].fluctuations
        for g, f in fl.items():
            init = f.score_initial
            print(seed, extra, g, "n_iter", f.n_iter, "ratio", f.rule_ratio, "eps", np.round(f.epsilon, 6))

print("== (2) rule_bound_se vs c on arm rows")
for kind in ("arm-means", "multi-arm", "strata", "missing-outcome", "weights", "clusters", "cross-fitted"):
    frame, columns, settings, units = KINDS[kind]()
    res = TMLE(**linear_in_sample(stopping="scaled_var", **settings)).fit(
        frame, outcome="Y", treatment="A", **columns
    ).single()
    check = score_check(res)
    n_u = len(frame) if units is None else frame[units].nunique()
    c = 1 / min(np.log(n_u), 10)
    for row in check.rows:
        if row.kind == "diagnostic":
            print(kind, row.name, "rule_bound_se", round(row.rule_bound_se, 6), "c", round(c, 6),
                  "residual_se", round(row.residual_se, 6))
