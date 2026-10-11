"""Large-n both-wrong limit of the F4 study fit, to declare the control's bias floor."""

import os
import time

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

from tests.studies import mar_arm_indexed_laws as laws
from tests.studies import multi_arm_mar_drtmle_properties as props

for n, seed in ((100_000, 901), (100_000, 902)):
    frame = laws.sample(props.LAW, n, seed)
    for configuration in ("both_wrong", "outcome_drift", "observation_drift"):
        t = time.perf_counter()
        result = props._fit(frame, configuration)
        line = [f"n={n} seed={seed} {configuration} ({time.perf_counter() - t:.0f} s)"]
        for suffix, name in props.CONTRASTS.items():
            estimate = result[name]
            line.append(
                f"{suffix}: bias {estimate.psi - props.TRUTHS[name]:+.5f} "
                f"se {estimate.std_error:.5f}"
            )
        print("  ".join(line), flush=True)
