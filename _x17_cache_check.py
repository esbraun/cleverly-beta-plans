"""Refit replicates of the per-arm study at HEAD and compare them with _x17_cache."""

import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
import cleverly  # noqa: E402

assert "beta-x17" in cleverly.__file__, cleverly.__file__
from tests.studies import canonical_ctmle_oat_per_arm as study  # noqa: E402

CACHE = "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_cache/"
cached = pd.read_csv(CACHE + "python-rows.csv.gz", float_precision="round_trip")
samples = pd.read_csv(CACHE + "samples.csv.gz", float_precision="round_trip")
truths = pd.read_csv(CACHE + "truth.csv", float_precision="round_trip")
warnings.simplefilter("ignore")
worst = {}
checked = 0
for scenario in study.SCENARIO_LAWS:
    for replicate in (0, 1, 399, 799):
        sample, truth_rows, rows = study._replicate((scenario, replicate, study.PRIMARY_N))
        new = pd.DataFrame(rows)
        old = cached[(cached["scenario"] == scenario) & (cached["replicate"] == replicate)]
        assert len(old) == len(new), (scenario, replicate, len(old), len(new))
        old = old.set_index("estimand").loc[new["estimand"]].reset_index()
        for column in new.columns:
            if column not in old.columns:
                continue
            a, b = new[column].to_numpy(), old[column].to_numpy()
            if np.issubdtype(np.asarray(a).dtype, np.number):
                diff = float(np.nanmax(np.abs(a.astype(float) - b.astype(float))))
                same_nan = bool(np.all(np.isnan(a.astype(float)) == np.isnan(b.astype(float))))
                assert same_nan, (scenario, replicate, column)
                worst[column] = max(worst.get(column, 0.0), diff)
            else:
                assert list(map(str, a)) == list(map(str, b)), (scenario, replicate, column)
        old_sample = samples[(samples["scenario"] == scenario) & (samples["replicate"] == replicate)]
        for column in sample.columns:
            if column in ("scenario",):
                continue
            a = sample[column].to_numpy(dtype=float)
            b = old_sample[column].to_numpy(dtype=float)
            worst["sample:" + column] = max(
                worst.get("sample:" + column, 0.0), float(np.nanmax(np.abs(a - b)))
            )
        old_truth = truths[(truths["scenario"] == scenario) & (truths["replicate"] == replicate)]
        new_truth = pd.DataFrame(truth_rows).set_index("estimand")["truth"]
        diff = float(np.max(np.abs(old_truth.set_index("estimand")["truth"].loc[new_truth.index] - new_truth)))
        worst["truth"] = max(worst.get("truth", 0.0), diff)
        checked += 1
print("replicates checked", checked)
for key, value in sorted(worst.items()):
    print(f"{key:30s} {value:.3g}")
