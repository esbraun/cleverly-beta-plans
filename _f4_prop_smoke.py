"""Property smoke for F4: per-fit cost and the both-wrong bias. Single process."""

import os
import time

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np

from tests.studies import multi_arm_mar_drtmle_properties as props

payloads = [p[0] for p in props._payloads(budget=None)]
# Cost at each size.
for size in props.RATE_SIZES:
    cell = [p for p in payloads if p[0] == "root_n_and_efficiency" and p[3] == size][:2]
    t = time.perf_counter()
    for payload in cell:
        props._fit_replication(payload)
    print(f"n={size}: {(time.perf_counter() - t) / len(cell):.2f} s per fit", flush=True)

# Both-wrong bias, and the drift cells for comparison.
for configuration in ("both_wrong", "outcome_drift"):
    cell = [p for p in payloads if p[0] == "corrected_mar_inference" and p[1] == configuration][:24]
    t = time.perf_counter()
    rows = [row for payload in cell for row in props._fit_replication(payload)]
    elapsed = (time.perf_counter() - t) / len(cell)
    for suffix in props.CONTRASTS:
        selected = [r for r in rows if r["cell"].endswith(suffix)]
        bias = np.array([r["estimate"] - r["truth"] for r in selected])
        print(
            f"{configuration} {suffix}: bias {bias.mean():+.4f} sd {bias.std(ddof=1):.4f} "
            f"se {np.mean([r['std_error'] for r in selected]):.4f} ({elapsed:.2f} s/fit)",
            flush=True,
        )

cell = [p for p in payloads if p[0] == "correction_necessity"][:4]
for payload in cell:
    print(props._fit_replication(payload))
