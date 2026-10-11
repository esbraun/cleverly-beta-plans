"""Smoke: 300 replicates of the boot_survival group at the declared n and B (not a repo file)."""

import time
import warnings

import numpy as np
import pandas as pd

from cleverly.utils.parallel import map_parallel
from tests.studies import full_refit_bootstrap_properties as props

warnings.simplefilter("ignore")


def run(replicate):
    start = time.perf_counter()
    try:
        rows = props._measure("boot_survival", replicate)
        return time.perf_counter() - start, rows, None
    except Exception as error:  # noqa: BLE001
        return time.perf_counter() - start, [], repr(error)


outcomes = map_parallel(run, [(r,) for r in range(300)], n_jobs=4)
errors = [e for _, _, e in outcomes if e]
rows = pd.DataFrame([row for _, rs, _ in outcomes for row in rs])
print("errors", len(errors), errors[:3])
print("seconds per replicate", np.mean([t for t, _, _ in outcomes]))
print(rows.groupby("cell").agg(cov=("covered", "mean"), se=("std_error", "mean"), sd=("estimate", "std"),
      failed=("bootstrap_failed", "mean"), requested=("bootstrap_requested", "mean")).to_string())
