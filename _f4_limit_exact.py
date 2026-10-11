"""The both-wrong limit on a near-exact realization of L3 (rounded cell counts)."""

import os
import sys
import time

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np
import pandas as pd

from tests.studies import multi_arm_mar_drtmle_properties as props
from tests.studies.canonical_multi_arm_mar_drtmle import fit_cleverly

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
law = props.LAW
rows = []
for w in range(3):
    for col, label in enumerate(law.labels):
        base = law.p_w[w] * law.g[w, col]
        for kind, prob in (
            ("y1", base * law.pi[w, col] * law.mu[w, col]),
            ("y0", base * law.pi[w, col] * (1 - law.mu[w, col])),
            ("miss", base * (1 - law.pi[w, col])),
        ):
            count = int(round(N * prob))
            y = 1.0 if kind == "y1" else (0.0 if kind == "y0" else np.nan)
            rows.append(pd.DataFrame({"W": [float(w)] * count, "A": [label] * count, "Y": [y] * count, "Delta": [0.0 if kind == "miss" else 1.0] * count}))
frame = pd.concat(rows, ignore_index=True)
print("rows", len(frame), flush=True)

designs = {
    "coarse_mu_only": {"mu": np.full_like(law.mu, 0.5)},
    "coarse_pi_only": {"pi": np.full_like(law.pi, 0.6)},
}
_unused = {
    "l3_wrong_tables": {"mu": props.WRONG["mu"], "pi": props.WRONG["pi"]},
    "coarse_mu05_pi06": {"mu": np.full_like(law.mu, 0.5), "pi": np.full_like(law.pi, 0.6)},
}
for tag, tables in designs.items():
    t = time.perf_counter()
    result = fit_cleverly(frame, simultaneous=False, **tables)
    line = [f"{tag} ({time.perf_counter() - t:.0f} s)"]
    for suffix, name in props.CONTRASTS.items():
        estimate = result[name]
        line.append(f"{suffix}: bias {estimate.psi - props.TRUTHS[name]:+.5f}")
    print("  ".join(line), flush=True)
