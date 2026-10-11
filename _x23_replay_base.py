"""X23 3.2: replay two replicates of each shipped missing-outcome/DR-TMLE study against its
committed artifacts (float_precision="round_trip"). Not a CI test."""

import importlib
import warnings

import numpy as np
import pandas as pd

import cleverly

assert "_x23_base" in cleverly.__file__
warnings.simplefilter("ignore")

STUDIES = {
    "canonical_mar_tmle": "tests/canonical/tmle_mar/replicates.csv.gz",
    "canonical_mar_drtmle": "tests/canonical/drtmle_mar/replicates.csv.gz",
    "canonical_drtmle": "tests/canonical/drtmle/replicates.csv.gz",
    "canonical_multi_arm_drtmle": "tests/canonical/multi_arm_drtmle/replicates.csv.gz",
}
COLUMNS = ("estimate", "std_error", "ci_lower", "ci_upper")

for module_name, path in STUDIES.items():
    module = importlib.import_module(f"tests.studies.{module_name}")
    committed = pd.read_csv(path, float_precision="round_trip")
    committed = committed.loc[committed["implementation"] == module.STUDY.implementation]
    worst = 0.0
    compared = 0
    for scenario in module.STUDY.scenarios:
        for replicate in (0, 1):
            if module_name == "canonical_multi_arm_drtmle":
                _, _, rows = module._replicate((scenario, replicate, module.PRIMARY_N))
            else:
                frame, truth = module.draw_scenario(scenario, module.PRIMARY_N, replicate)
                rows = module.cleverly_rows(frame, truth, scenario, replicate)
            for row in rows:
                match = committed.loc[
                    (committed["scenario"] == scenario)
                    & (committed["replicate"] == replicate)
                    & (committed["estimand"] == row["estimand"])
                ]
                assert len(match) == 1, (module_name, scenario, replicate, row["estimand"])
                for column in COLUMNS:
                    a = float(row[column])
                    b = float(match.iloc[0][column])
                    if np.isnan(a) and np.isnan(b):
                        continue
                    worst = max(worst, abs(a - b))
                    compared += 1
    print(f"{module_name}: {compared} values compared, largest |difference| {worst:.3e}", flush=True)
