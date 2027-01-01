"""Condense pytest and Ruff logs. Run from the merge, with the log directory as argument."""

import re
import sys
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
logs = Path(sys.argv[1])
groups = [
    "blip_projection_exact cumulative_bound_omission longitudinal_bounds longitudinal_repeats silent_outcome_routes",
    "serialization working_model_constant_cells arm_leverage_compositions constant_arm_any_outcome",
    "fitted_policy hazard_limit_targets learned_regimen_fold_covariance learned_rule_compositions learned_rule_fold_covariance learned_rule_fold_pairs",
    "outcome_floor_witnesses positive_weight_nodes projection_guard sequential_baselines simultaneous_cells",
    "learned_rule_in_sample_harness learned_rule_optimal_value_harness learned_rule_ovb_limits_design learned_rule_strata_harness",
    "sdr_repeated_method_study thin_node_supplement_design working_model_few_events_design",
    "few_cluster_longitudinal_committed_record few_cluster_point_estimands_record",
    "few_cluster_floor_design",
    "plotting_result_matrix",
    "estimand_floors",
    "estimand_floor_snapshot",
]
for key in (
    "focus",
    "main1",
    "main3",
    "x3853",
    "static1",
    *(f"extra{i}" for i in range(len(groups))),
    "lint",
    "format",
):
    lines = (
        (logs / (("matrix" if key == "extra8" else key) + ".log"))
        .read_text(encoding="utf8")
        .splitlines()
    )
    print(key + " " + groups[int(key[5:])] if key.startswith("extra") else key)
    failures = [
        s.split(" - ")[0]
        for s in lines
        if s.startswith(("FAILED tests/", "ERROR tests/"))
    ]
    print(*failures, sep="\n")
    errors = Counter()
    for s in lines:
        if not s.startswith("E   "):
            continue
        s = s.replace(chr(92) * 2, "/")
        m = re.search(r"tests[/\\]canonical[/\\]([^'\" ]+)", s)
        if m:
            errors[re.sub(r"[/\\\\]+", "/", m[0].rstrip(","))] += 1
        elif re.match(r"E   \w+(Error|Exception):", s):
            errors[s[4:].split(":")[0]] += 1
    print(dict(errors))
    print(lines[-1])
for key in ("main", "x385"):
    other = (here / (key + ".txt")).read_text().splitlines()
    current = (here / "tmle.txt").read_text().splitlines()
    assert len(other) == 9 and all(row in current for row in other)
    print(key, "9 exact matches")

from subprocess import check_output

missing = {
    "msm_cumulative_bound": ["property-replicates.parquet"],
    "learned_rule_in_sample": ["property-replicates.parquet"],
    "thin_node_supplement": ["property-replicates.parquet"],
    "working_model_few_events": ["property-replicates.parquet"],
    "few_cluster_point_estimands": [
        "property-moments.parquet",
        "property-audit-rows.parquet",
        "pilot-data-readings.csv.gz",
    ],
    "few_cluster_longitudinal_designs": ["pilot-gates.csv.gz", "pilot-cells.csv.gz"],
    "few_cluster_longitudinal_msm": ["pilot-gates.csv.gz"],
    "continuous_time_longitudinal": ["longitudinal-rows.csv.gz"],
    "few_cluster_floor_tmle": [
        "property-replicates.part-001.parquet",
        "property-replicates.part-002.parquet",
        "pilot-raw-log.csv.gz",
    ],
}
for slug, files in missing.items():
    for file in files:
        path = f"tests/canonical/{slug}/{file}"
        rows = check_output(["git", "ls-files", "-t", "--", path], text=True).strip()
        print(rows or "check shard names " + path)
        assert not Path(path).exists() and rows.startswith("S ")
