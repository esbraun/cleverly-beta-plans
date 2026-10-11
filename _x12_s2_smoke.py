"""Quick single-process check of the S2 fits on each scenario."""

import time
import warnings

import numpy as np

from tests.studies import canonical_longitudinal_mtp as study

warnings.simplefilter("ignore")
for scenario in study.LABELS:
    start = time.perf_counter()
    frame, truth = study.draw_scenario(scenario, 2000, 0)
    result = study.fit(frame, scenario)
    columns = study.pairing_columns(result, frame, scenario)
    elapsed = time.perf_counter() - start
    rows = study.result_rows(result, truth, scenario, 0)
    print(scenario, f"{elapsed:.2f}s", len(columns))
    for row in rows:
        print(
            f"   {row['estimand']:45s} est {row['estimate']:.4f} truth {row['truth']:.4f} "
            f"se {row['std_error']:.4f} init {row['initial_estimate']:.4f}"
        )
    for name, values in list(columns.items())[:4]:
        print("   ", name, float(np.mean(values)), float(np.max(values)))
