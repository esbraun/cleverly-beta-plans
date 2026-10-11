"""Capture the pre-F4 K = 2 pin literals and replay against the committed artifact."""

import os
import time

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import pandas as pd

import cleverly
from tests.studies import canonical_mar_drtmle as study

print(cleverly.__file__)
art = pd.read_csv(
    "tests/canonical/drtmle_mar/replicates.csv.gz", float_precision="round_trip"
)
art = art[art.implementation == study.STUDY.implementation]
for replicate in (0, 1):
    frame, _ = study.draw_scenario(study.SCENARIO, study.PRIMARY_N, replicate)
    start = time.perf_counter()
    result = study.fit_cleverly(frame)
    elapsed = time.perf_counter() - start
    print(f"replicate {replicate}: {elapsed:.2f}s")
    for name in study.ESTIMANDS:
        est = result[name]; psi = float(est.psi)
        se = float(est.std_error)
        row = art[(art.replicate == replicate) & (art.estimand == name)].iloc[0]
        print(
            f"  {name}: psi={psi.hex()} se={se.hex() if se is not None else None} "
            f"artifact_psi_eq={psi == row.estimate} artifact_se_eq={se == row.std_error}"
        )
