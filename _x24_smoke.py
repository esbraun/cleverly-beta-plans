"""X24 disposable smoke: 20 replications per property cell, and 20 primary replications."""

import sys
import time
import warnings

import pandas as pd

from tests.studies import clustered_few_cluster_properties as few_properties
from tests.studies import clustered_few_cluster_tmle as few_study
from tests.studies import clustered_unequal_cvtmle as unequal_study
from tests.studies import clustered_unequal_properties as unequal_properties

warnings.simplefilter("ignore")
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 300)
which = sys.argv[1]
budget = int(sys.argv[2]) if len(sys.argv) > 2 else 20
study, properties = (
    (unequal_study, unequal_properties) if which == "A" else (few_study, few_properties)
)
start = time.time()
rows = properties.generate_property_rows(n_jobs=1, budget=budget)
fits = time.time() - start
print("property seconds", round(fits, 1), "rows", len(rows), "failed", int(rows.failed_replicates.max()))
failed = rows.loc[rows.failed_replicates > 0, "cell"].unique()
print("cells with failures:", list(failed))
if len(failed) == 0:
    summary = properties.summarize_properties(rows)
    print(summary[["property", "cell", "role", "coverage", "se_ratio", "passed"]].to_string())
start = time.time()
drawn = study.draw_and_fit(replicates=budget, n=study.PRIMARY_N, n_jobs=1)
primary = drawn[2] if isinstance(drawn, tuple) else drawn
print("primary seconds", round(time.time() - start, 1), "rows", len(primary))
print(primary.groupby(["scenario", "estimand"])[["covered"]].mean())
