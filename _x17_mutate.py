"""Run each X17 mutation in its own single-process pytest session and record the verdict.

Usage: python _x17_mutate.py  (from the X17 worktree, with its venv's python)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17"
PLANS = "C:/Users/erics/Documents/Projects/cleverly-beta-plans"
PER_ARM = "tests/unit/test_outcome_adaptive_per_arm.py"
STATUS = "tests/unit/test_outcome_adaptive_status.py"

#: mutation -> (selected tests, tests that must fail)
MUTATIONS = {
    "swap_columns": (
        [f"{PER_ARM}::TestTheDesignIsPerArm", f"{PER_ARM}::test_the_fit_is_the_longhand_construction"],
        ["test_the_tied_arm_takes_the_pooled_projection", "test_the_fit_is_the_longhand_construction"],
    ),
    "block_diagonal": (
        [f"{PER_ARM}::test_the_contrast_reads_the_joint_covariance"],
        ["test_the_contrast_reads_the_joint_covariance"],
    ),
    "shared_coefficient": (
        [
            f"{PER_ARM}::test_each_arm_coefficient_is_a_scalar_fluctuation",
            f"{PER_ARM}::test_every_arms_score_is_solved",
        ],
        ["test_each_arm_coefficient_is_a_scalar_fluctuation", "test_every_arms_score_is_solved"],
    ),
    "complement_simplex": (
        [f"{PER_ARM}::TestTheDesignIsPerArm", f"{PER_ARM}::test_the_fit_is_the_longhand_construction"],
        ["test_the_tied_arm_takes_the_pooled_projection", "test_the_fit_is_the_longhand_construction"],
    ),
    "observed_design": (
        [f"{PER_ARM}::test_the_fit_is_the_longhand_construction"],
        ["test_the_fit_is_the_longhand_construction"],
    ),
    "stitched_global": (
        ["tests/unit/test_ctmle.py::TestOutcomeAdaptiveCrossFitting"],
        ["test_validation_outcomes_cannot_reach_their_own_propensity[per_arm]"],
    ),
    "eif_curve": (
        [f"{PER_ARM}::TestTheCurveIsTheoremOnes"],
        ["test_the_curve_equals_the_projection_curve_row_by_row"],
    ),
    "ignore_flag": (
        [f"{STATUS}::TestTheStatusIsTheHooksToWithhold::test_the_revert_flag_withholds_every_admitted_case"],
        ["test_the_revert_flag_withholds_every_admitted_case"],
    ),
    "drop_weights": (
        [f"{PER_ARM}::test_integer_weights_equal_duplicated_rows"],
        ["test_integer_weights_equal_duplicated_rows"],
    ),
}


def run(mutation: str, selected: list[str]) -> tuple[int, str]:
    env = dict(os.environ)
    env["X17_MUTATION"] = mutation
    env["PYTHONPATH"] = f"{WT};{PLANS}"
    command = [
        f"{WT}/.venv/Scripts/python.exe", "-m", "pytest", "-q", "-n", "0",
        "-p", "no:cacheprovider", "-p", "_x17_mutation_plugin", "-rfE", *selected,
    ]
    done = subprocess.run(command, cwd=WT, env=env, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def main() -> None:
    results = {}
    only = sys.argv[1:] or list(MUTATIONS)
    for mutation in only:
        selected, must_fail = MUTATIONS[mutation]
        code, text = run(mutation, selected)
        failed = set(re.findall(r"^(?:FAILED|ERROR) \S+::(\S+?)(?: - |$)", text, flags=re.M))
        failed_names = {name.split("::")[-1] for name in failed}
        applied = f"[x17] applied mutation {mutation}" in text
        caught = all(
            any(name == want or name.startswith(want + "[") for name in failed_names)
            for want in must_fail
        )
        results[mutation] = {
            "applied": applied,
            "exit": code,
            "failed": sorted(failed_names),
            "caught": bool(applied and caught),
        }
        print(mutation, results[mutation], flush=True)
        if not applied:
            print(text[-3000:])
    code, text = run("", [PER_ARM, STATUS])
    results["(none)"] = {"exit": code, "tail": text.strip().splitlines()[-1]}
    print("(none)", results["(none)"])
    with open(f"{PLANS}/_x17_mutations.json", "w") as handle:
        json.dump(results, handle, indent=2)


if __name__ == "__main__":
    main()
