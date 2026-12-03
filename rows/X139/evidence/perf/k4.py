"""X139 plan 5.2 K4: one measured fit at n 20,000, p 100, cross-fitting off, two Cox members.

Run from a cleverly-tmle checkout (candidate):  python k4.py <out.json>
Each phase's tracemalloc peak, traced as the memory tests trace it, against its prediction.
"""

from __future__ import annotations

import json
import sys
import time

sys.path.insert(0, ".")
from tests.unit import test_continuous_survival_memory as t  # noqa: E402
from cleverly.survival import CoxHazard  # noqa: E402

start = time.perf_counter()
data = t._data(20_000, 1, covariates=100)
library = [CoxHazard("treatment"), CoxHazard("main")]
estimator = t._estimator(hazard_library=library, censoring_library=library, cross_fit=False)
measured = t._measure(estimator, data, resident=0.0)
record = {
    "seconds": time.perf_counter() - start,
    "peaks": measured.peaks,
    "predicted": measured.predicted,
    "ratio": {w: measured.peaks[w] / measured.predicted[p] for w, p in t._windows(measured)},
}
print(json.dumps(record, indent=1))
open(sys.argv[1], "w").write(json.dumps(record, indent=1))
