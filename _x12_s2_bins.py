import sys, warnings, time
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12/src")
import numpy as np
warnings.simplefilter("ignore")
from tests.studies import canonical_longitudinal_mtp as study
from tests.studies import longitudinal_mtp_common as common
from tests.studies import longitudinal_mtp_properties as props
bins = int(sys.argv[1])
study.DENSITY_BINS = bins
import tests.studies.longitudinal_mtp_properties as p2
frame = common.sample_continuous(100_000, 20261051)
t = time.time()
plans = {"natural": common.NATURAL, "up then history": common.continuous_regimens()["up then history"], "up": common.UP}
r = study.fit(frame, study.CONTINUOUS, configuration="mechanism_correct", plans=plans)
truth = study.TRUTH[study.CONTINUOUS]
for name in ("ate_regimen[up then history vs natural]", "ate_regimen[up vs natural]"):
    sd = 0.36617050902974607 if "history" in name else 0.39050650977914014
    print(bins, name, r[name].psi, truth[name], abs(r[name].psi - truth[name]) / (sd / np.sqrt(2000)), time.time() - t)
