"""X14 study H design numbers: the both-wrong control's limit bias, by Monte Carlo.

Eight draws of 20,000 rows at fresh seeds 9,140,000 + i; the standardized bias is in
efficiency-bound standard errors at n = 2,000.  Run from the cleverly-tmle worktree root.
"""
import sys, warnings, numpy as np
from tests.studies import point_survival_hazard_properties as p
label = "survival_t5"
truth = p.TRUTHS[label][p.ESTIMAND[label]]
se = p.EFFICIENCY_SD[label] / np.sqrt(2000)
for targeting in sys.argv[1:] or ["iterative"]:
    for configuration in ("both_wrong", "mechanism_correct"):
        values, plugins = [], []
        for i in range(8):
            frame = p.draw(label, 20_000, 9_140_000 + i)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                result = p.fit_label(label, frame, configuration=configuration, targeting=targeting)
            values.append((result[p.ESTIMAND[label]].psi - truth) / se)
            plugins.append((p.plug_in(result, p.ESTIMAND[label]) - truth) / se)
        values = np.array(values); plugins = np.array(plugins)
        print(targeting, configuration, "targeted bias", round(values.mean(), 3), "mcse", round(values.std(ddof=1) / np.sqrt(8), 3),
              "plug-in bias", round(plugins.mean(), 3), "mcse", round(plugins.std(ddof=1) / np.sqrt(8), 3), flush=True)
