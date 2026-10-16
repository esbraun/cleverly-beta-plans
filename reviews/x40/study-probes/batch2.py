import sys, time, json
import numpy as np
from tests.studies import mtp_boundaries_common as common
from tests.studies import mtp_tuning_properties as T
t0=time.time()
print("p3_bound", repr(common.contrast_sd("p3", common.BOUND_DRAWS)), time.time()-t0, flush=True)
for kind in ("dose_quantile", "quantile_regression"):
    for rule in ("silverman", "undersmoothed"):
        t0=time.time()
        print("kernel", kind, rule, json.dumps(T.kernel_biases(kind, rule)), time.time()-t0, flush=True)
