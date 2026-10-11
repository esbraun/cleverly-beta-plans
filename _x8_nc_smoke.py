"""X8 remediation: smoke of the stacked natural-course calibration cells."""
import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore")
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as props

reps = int(sys.argv[1])
rows = []
start = time.time()
for r in range(reps):
    frame = law.missing_sample(2000, props._seed("interval_calibration", "natural_course", r))
    rows += props._calibration(frame, "natural_course", r, 2000, reps)
print("seconds", round(time.time() - start, 1))
d = pd.DataFrame(rows)
print(d.groupby("cell").apply(lambda x: pd.Series(dict(
    R=len(x), sd=x.estimate.std(), se=x.std_error.mean(), ratio=x.std_error.mean() / x.estimate.std(),
    bias_sd=(x.estimate - x.truth).mean() / x.estimate.std(), cover=x.covered.mean(),
    eff=x.estimate.std() * np.sqrt(2000)))).round(3).to_string())
print({k: round(v, 3) for k, v in props.EFFICIENCY_SD.items() if k.startswith("natural")})
