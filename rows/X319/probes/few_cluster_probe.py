"""Refit the working-model and projection cells of ``few-cluster-point-estimands``, base or head.

    PYTHONPATH=src:. python few_cluster_probe.py R OUT --jobs J

The study has its own driver, so ``shift_probe.py`` cannot read it. This keeps the first ``R`` draws of
the property stream for every key whose option fits coefficients at the cluster ``--counts``, with the positive arm alone.
"""

from __future__ import annotations

import argparse
import warnings
from pathlib import Path

import pandas as pd
from joblib import Parallel, delayed

parser = argparse.ArgumentParser()
parser.add_argument("replicates", type=int)
parser.add_argument("out", type=Path)
parser.add_argument("--counts", type=int, nargs="+", default=[6, 10, 20, 39])
parser.add_argument("--jobs", type=int, default=2)
arguments = parser.parse_args()

from tests.studies import few_cluster_point_estimands as study  # noqa: E402


def one(key: tuple[str, str, int]) -> tuple[pd.DataFrame, list[dict]]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        rows = study.key_rows(key, stream="property", replicates=arguments.replicates)
    lost = [dict(record) for record in rows.attrs.get("lost", [])]
    rows = rows[rows["cell"].str.endswith("__t_reference")] if len(rows) else rows
    return rows.reset_index(drop=True), lost


keys = [key for key in study.keys() if key[1].startswith(("msm_", "projection_"))
        and key[2] in arguments.counts]
found = Parallel(n_jobs=arguments.jobs, verbose=5)(delayed(one)(key) for key in keys)
frame = pd.concat([rows for rows, _ in found], ignore_index=True)
frame.attrs = {}
frame.to_pickle(arguments.out)
pd.DataFrame([record for _, lost in found for record in lost]).to_pickle(f"{arguments.out}.lost")
print(len(keys), "keys", len(frame), "rows")
