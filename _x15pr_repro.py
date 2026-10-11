"""Post-run review probe: recompute a few primary replicates and compare to committed rows."""

import importlib
import sys

import numpy as np
import pandas as pd

import cleverly

print("cleverly", cleverly.__file__)
assert "cleverly-tmle-beta-x15" in cleverly.__file__

CACHE = "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x15_run2b_cache/python-rows.csv.gz"
STUDIES = {
    "known_mechanism": "tests.studies.canonical_known_mechanism",
    "known_mechanism_drtmle": "tests.studies.canonical_known_mechanism_drtmle",
    "known_node_mechanisms": "tests.studies.canonical_known_node_mechanisms",
}
REPS = (0, 1, 537, 999)

for folder, name in STUDIES.items():
    module = importlib.import_module(name)
    committed = pd.read_csv(
        f"tests/canonical/{folder}/replicates.csv.gz", float_precision="round_trip"
    )
    committed = committed.loc[committed["implementation"] == module.STUDY.implementation]
    worst = 0.0
    count = 0
    for scenario in module.STUDY.scenarios:
        for rep in REPS:
            out = module._replicate((scenario, rep, module.PRIMARY_N))
            rows = pd.DataFrame(out[-1])
            for row in rows.itertuples():
                match = committed.loc[
                    (committed["scenario"] == scenario)
                    & (committed["replicate"] == rep)
                    & (committed["estimand"] == row.estimand)
                ]
                assert len(match) == 1, (scenario, rep, row.estimand, len(match))
                for column in ("estimate", "std_error", "initial_estimate"):
                    diff = abs(float(match[column].iloc[0]) - float(getattr(row, column)))
                    worst = max(worst, diff)
                count += 1
    print(folder, "rows compared", count, "max abs diff", worst)

cache = pd.read_csv(CACHE, float_precision="round_trip")
drt = pd.read_csv(
    "tests/canonical/known_mechanism_drtmle/replicates.csv.gz", float_precision="round_trip"
)
drt = drt.loc[drt["implementation"] == "cleverly-known-mechanism-drtmle"]
key = ["scenario", "replicate", "estimand"]
merged = drt.merge(cache, on=key, suffixes=("", "_cache"))
print("cache rows", len(cache), "committed rows", len(drt), "merged", len(merged))
for column in ("estimate", "std_error", "initial_estimate", "truth"):
    print(column, "max abs diff vs cache", float(np.max(np.abs(merged[column] - merged[column + "_cache"]))))
sys.stdout.flush()
