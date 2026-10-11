"""X27 pre-declaration probes: failure-only probe, band design, coverage power."""

import json
import sys
import time

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"
sys.path[:0] = [WT, WT + "/src"]

import numpy as np  # noqa: E402

from tests.studies import crossfit_longitudinal_msm_properties as p  # noqa: E402
from tests.studies.canonical_crossfit_longitudinal_msm import (  # noqa: E402
    PRIMARY_N,
    SCENARIO,
    STUDY,
    draw_from_seed,
    fit_cleverly,
)
from tests.studies.default_band_properties import _curves, control_power, design  # noqa: E402
from tests.studies.evidence.seeds import stream_seed  # noqa: E402

mode = sys.argv[1]
if mode == "failure":
    draws = int(sys.argv[2])
    start = time.time()
    counts = p.failure_probe(draws, n_jobs=int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    print(json.dumps(counts, indent=1))
    print(f"{draws} draws per fit set, {time.time() - start:.0f}s")
elif mode == "band":
    total = None
    for index in range(10):
        frame, _ = draw_from_seed(SCENARIO, PRIMARY_N, stream_seed(STUDY, "design", "band", index))
        curves = _curves(fit_cleverly(frame))
        centred = curves - curves.mean(axis=0)
        covariance = centred.T @ centred / len(centred)
        total = covariance if total is None else total + covariance
    sd = np.sqrt(np.diag(total))
    correlation = total / np.outer(sd, sd)
    print("correlation", correlation.tolist())
    for replicates in (2_400, 4_000, 9_600):
        found = design(correlation, replicates)
        print(
            replicates,
            f"p0={found.p0:.4f} critical={found.critical:.3f}",
            f"power(p0)={found.control_power:.4f}",
            f"power(p0+0.005)={control_power(found.p0 + 0.005, replicates):.4f}",
        )
