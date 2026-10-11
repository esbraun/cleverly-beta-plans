"""X8 W-B replay: the first five primary replications of each study the change touches.

Recomputes the subject rows with this tree and compares them to the committed
``replicates.csv.gz``.  Prints the largest absolute difference per study.
"""

import importlib
import sys
import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore")
STUDIES = sys.argv[1:] or [
    "canonical_incremental_interventions",
    "canonical_point_msm",
    "canonical_drtmle",
    "canonical_multi_arm_drtmle",
    "canonical_mar_drtmle",
    "canonical_mar_natural_course",
    "canonical_stratified_tmle",
]
for name in STUDIES:
    module = importlib.import_module(f"tests.studies.{name}")
    record = module.STUDY
    drawn = module.draw_and_fit(replicates=5, n=record.n, n_jobs=1)
    rows = drawn[2] if isinstance(drawn, tuple) else drawn
    committed = pd.read_csv(record.artifacts / "replicates.csv.gz", float_precision="round_trip")
    committed = committed.loc[
        (committed["implementation"] == record.implementation) & (committed["replicate"] < 5)
    ]
    key = ["scenario", "replicate", "estimand"]
    merged = rows.merge(committed, on=key, suffixes=("_new", "_old"))
    assert len(merged) == len(rows) == len(committed), (name, len(merged), len(rows), len(committed))
    worst = 0.0
    for column in ("estimate", "std_error", "ci_lower", "ci_upper"):
        diff = np.abs(merged[f"{column}_new"].astype(float) - merged[f"{column}_old"].astype(float))
        worst = max(worst, float(np.nanmax(diff)))
    print(f"{name}: {len(merged)} rows, max abs difference {worst!r}", flush=True)
