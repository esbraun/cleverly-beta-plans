"""Dry run of the property pipeline at 3 replicates per cell (not a repo file)."""

import warnings

import pandas as pd

from cleverly.utils.parallel import map_parallel
from tests.studies import canonical_full_refit_bootstrap as study
from tests.studies import full_refit_bootstrap_properties as props

warnings.simplefilter("ignore")
for spec in study.CELLS:
    spec["replicates"] = 3
rows_out = map_parallel(props._fit_replication, props.payloads(), n_jobs=16)
rows = pd.DataFrame([row for result in rows_out for row in result])
rows = rows.loc[:, [*props.REPLICATE_COLUMNS, *props.BOOTSTRAP_COLUMNS]].assign(requested_replicates=3)
summary = props.summarize_properties(rows)
print(summary[["property", "cell", "role", "passed", "bootstrap_failed_fraction", "bootstrap_conditional"]].to_string())
print(sorted(summary["cell"]) == sorted(study.STUDY.property_cells["interval_calibration"]))
