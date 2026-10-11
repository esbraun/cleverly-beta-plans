"""X8 remediation: the both-wrong (1, a) logit-MSM control's own SD and standardized bias."""
import sys
import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore")
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as props

reps = int(sys.argv[1])
rows = []
for configuration in ("both_wrong", "outcome_correct", "treatment_correct", "both_correct"):
    for r in range(reps):
        frame = law.sample(2000, props._seed("double_robustness", configuration, r))
        out = props._double_robustness(frame, configuration, r, 2000, reps)
        rows += out
d = pd.DataFrame(rows)
g = d.groupby("cell")
print(g.apply(lambda x: pd.Series(dict(
    R=len(x), sd=x.estimate.std(), se=x.std_error.mean(), ratio=x.std_error.mean() / x.estimate.std(),
    bias_own_sd=(x.estimate - x.truth).mean() / x.estimate.std(),
    ci=2.576 / np.sqrt(len(x))))).round(3).to_string())
