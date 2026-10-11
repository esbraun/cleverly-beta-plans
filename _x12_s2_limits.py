"""Large-sample limits of the S2 controls, and a 20-draw failure probe. Not committed."""

import json
import sys
import time
import warnings
from pathlib import Path

WT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")
sys.path.insert(0, str(WT))
sys.path.insert(0, str(WT / "src"))
import numpy as np  # noqa: E402

warnings.simplefilter("ignore")
from tests.studies import canonical_longitudinal_mtp as study  # noqa: E402
from tests.studies import longitudinal_mtp_common as common  # noqa: E402
from tests.studies import longitudinal_mtp_properties as props  # noqa: E402

out = {}
n = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
frame = common.sample_continuous(n, 20261051)
start = time.time()
wrong = props.continuous_fit(frame, "both_wrong")[props.UP].psi
out["both_wrong_limit"] = wrong
out["both_wrong_separation"] = abs(wrong - study.TRUTH[study.CONTINUOUS][props.UP]) / (
    props.EFFICIENCY_SD["up"] / np.sqrt(props.DOUBLE_ROBUST_N)
)
dropped = props.history_fit(frame, drop_inverse=True)[props.HISTORY].psi
declared = props.history_fit(frame)[props.HISTORY].psi
out["inverse_dropped_limit"] = dropped
out["inverse_declared_limit"] = declared
truth = study.TRUTH[study.CONTINUOUS][props.HISTORY]
scale = 0.36617050902974607 / np.sqrt(props.INVERSE_N)
out["inverse_dropped_separation"] = abs(dropped - truth) / scale
out["inverse_declared_separation"] = abs(declared - truth) / scale
out["limit_seconds"] = time.time() - start
print(json.dumps(out), flush=True)
start = time.time()
probe = props.failure_probe(int(sys.argv[2]) if len(sys.argv) > 2 else 20, n_jobs=1)
print(json.dumps(probe), flush=True)
print("probe seconds", time.time() - start, flush=True)
