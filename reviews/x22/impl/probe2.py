"""Probe: what the stratified mean fluctuation's thresholds are, and which columns the
rule_bound_se of the marginal arm rows reads."""
import sys
import warnings
import numpy as np

sys.path.insert(0, "/tmp/claude-0/x22-review-wt")
from tests.conftest import linear_in_sample  # noqa: E402
from tests.unit.test_stopping_rule_engines import KINDS  # noqa: E402
from cleverly.estimators import TMLE  # noqa: E402

warnings.simplefilter("ignore")
frame, columns, settings, units = KINDS["strata"]()
res = TMLE(**linear_in_sample(stopping="scaled_var", **settings)).fit(
    frame, outcome="Y", treatment="A", **columns
).single()
rep = res.repeats[0]
for g, f in rep.fluctuations.items():
    print(g, "names", f.names, "thr", f.thresholds, "ratio", f.rule_ratio,
          "stratified", None if f.stratified is None else (f.stratified.names, f.stratified.thresholds))
n = len(frame)
c = 1 / np.log(n)
for name in ("ey1", "ey0"):
    est = res.estimates[name]
    ic = np.asarray(est.influence_curve if hasattr(est, "influence_curve") else est.ic)
    sd = np.std(ic, ddof=1)
    print(name, "plugin_se", est.plugin_std_error, "sd(ic)/sqrt(n)", sd / np.sqrt(n),
          "c*se/se", c)
