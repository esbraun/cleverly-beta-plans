"""Pipeline smoke: three replications per property cell, then the summary. No verdict is read."""

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import pandas as pd

from tests.studies import multi_arm_mar_drtmle_properties as props

payloads = [((p[0], p[1], p[2], p[3], 3, p[5], p[6]),) for (p,) in props._payloads(budget=3)]
rows = pd.DataFrame([row for (payload,) in payloads for row in props._fit_replication(payload)])
controls = props.calibration_controls(
    rows,
    props.STUDY,
    labels=("ate",),
    efficiency_bounds={"ate": props.EFFICIENCY_SD},
    calibration_n=props.CALIBRATION_N,
    shrunken_se_factor=props.SHRUNKEN_SE_FACTOR,
    critical=props.CRITICAL,
)
rows = pd.concat([rows, controls], ignore_index=True)
summary = props.summarize_properties(rows)
declared = {(f, c) for f, cells in props.STUDY.property_cells.items() for c in cells}
published = set(zip(summary["property"], summary["cell"], strict=True))
print("missing:", sorted(declared - published))
print("extra:", sorted(published - declared))
print("columns ok:", len(summary), "rows")
