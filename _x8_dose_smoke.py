"""X8 remediation: 40-replication smoke of the dose MSM cells, SE ratio and standardized bias."""
import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore")
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as props

reps = int(sys.argv[1]) if len(sys.argv) > 1 else 40
rows = []
start = time.time()
for link in ("identity", "logit"):
    for r in range(reps):
        frame = law.l2_sample(2000, props._seed("interval_calibration", f"continuous_{link}", r))
        result = props.fit_dose(frame, link)
        truth = law.l2_truths(link)
        for name, estimate in result.estimates.items():
            rows.append(dict(link=link, r=r, name=name, est=estimate.psi, se=estimate.std_error,
                             truth=truth[name]))
    print(link, "done", round(time.time() - start, 1), flush=True)
d = pd.DataFrame(rows)
g = d.groupby(["link", "name"])
out = g.apply(lambda x: pd.Series(dict(
    sd=x.est.std(), se=x.se.mean(), ratio=x.se.mean() / x.est.std(),
    bias_sd=(x.est - x.truth).mean() / x.est.std(),
    cover=((x.est - 1.96 * x.se <= x.truth) & (x.truth <= x.est + 1.96 * x.se)).mean())))
print(out.round(3).to_string())
d.to_csv("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x8_dose_smoke.csv", index=False)
