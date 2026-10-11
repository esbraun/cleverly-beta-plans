"""Single-process smoke of the S2 property grid with budget 1, timing per fit set. Not committed."""

import sys
import time
import warnings

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12/src")

from tests.studies import longitudinal_mtp_properties as properties  # noqa: E402

warnings.simplefilter("ignore")
draws = int(sys.argv[1]) if len(sys.argv) > 1 else 1
for family, label, configuration, n, replicates, law_name in properties.FIT_SETS:
    start = time.perf_counter()
    rows = []
    for replicate in range(draws):
        rows.extend(
            properties._fit_set_rows(
                (family, label, configuration, replicate, n, draws, law_name)
            )
        )
    elapsed = (time.perf_counter() - start) / draws
    shown = ", ".join(f"{row['cell']}={row['estimate']:.4f}/{row['truth']:.4f}" for row in rows[:2])
    print(f"{family}/{label} n={n} {elapsed:.2f}s/draw x {replicates} = {elapsed * replicates:.0f}s :: {shown}")
start = time.perf_counter()
band = properties._band_rows((0, 1))
print(f"band {time.perf_counter() - start:.2f}s/draw x {properties.BAND_REPLICATES}")
