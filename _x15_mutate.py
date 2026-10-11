"""X15 source mutation proofs: one mutation at a time, restored and hash-checked after each.

Run from the X15 worktree root with its venv: python <this> [name ...]
A sha256 backup of every touched file is written to _x15_backup/ before the first mutation.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
assert ROOT.name == "cleverly-tmle-beta-x15", ROOT
PY = str(ROOT / ".venv" / "Scripts" / "python.exe")
P = "tests/unit/test_known_treatment_mechanism.py"
L = "tests/unit/test_known_node_mechanisms.py"
BACKUP = Path(__file__).with_name("_x15_backup")

MUTATIONS = {
    "M1 vector read as levels[0]": (
        "src/cleverly/data/known_mechanism.py",
        "            values = np.column_stack([1.0 - values, values])",
        "            values = np.column_stack([values, 1.0 - values])",
        [f"{P}::test_a_known_mechanism_recovers_the_truth_under_a_wrong_outcome_regression"],
    ),
    "M2 carrier ignored": (
        "src/cleverly/estimators/_nuisance.py",
        "    elif fit_treatment and data.known_treatment is not None:",
        "    elif fit_treatment and data.known_treatment is not None and False:",
        [
            f"{P}::test_a_known_mechanism_recovers_the_truth_under_a_wrong_outcome_regression",
            f"{P}::test_a_known_mechanism_and_an_intercept_only_estimate_differ",
        ],
    ),
    "M3 truncated without refusal": (
        "src/cleverly/estimators/tmle.py",
        "            if np.any(moved):\n                raise CapabilityError(\n                    moved_known_values_refusal(",
        "            if np.any(moved) and False:\n                raise CapabilityError(\n                    moved_known_values_refusal(",
        [f"{P}::test_the_bound_rule_refuses_a_bound_that_moves_a_known_value"],
    ),
    "M4 curve at another mechanism": (
        "src/cleverly/inference/influence.py",
        None,
        None,
        [f"{P}::test_the_reported_curve_is_the_efficient_curve_at_the_known_mechanism"],
    ),
    "M5 no g fluctuation when known": (
        "src/cleverly/estimators/drtmle.py",
        "    def _reduction(self, data: CausalData, nuisance: NuisanceEstimates) -> ReductionSpec | None:",
        None,
        [f"{P}::test_the_known_mechanism_is_fluctuated_under_the_q_guard"],
    ),
    "M6 mapping by position": (
        "src/cleverly/data/known_mechanism.py",
        "    for label, probabilities in supplied.items():\n        index = _level_index(label, levels)",
        "    for position, (label, probabilities) in enumerate(supplied.items()):\n        index = position if _level_index(label, levels) < len(levels) else len(levels)",
        [f"{P}::test_a_known_mechanism_recovers_the_truth_under_a_wrong_outcome_regression"],
    ),
    "M7 node read at a fixed arm": (
        "src/cleverly/longitudinal/sequential.py",
        "                {plan.label: declared[rows, plan.arm(time).astype(np.int64)] for plan in plans}",
        "                {plan.label: declared[rows, np.ones(data.n, dtype=np.int64)] for plan in plans}",
        [
            f"{L}::test_a_wrong_outcome_regression_with_known_factors_recovers_the_truth",
        ],
    ),
    "M7b node read at the observed arm (equivalent)": (
        "src/cleverly/longitudinal/sequential.py",
        "                {plan.label: declared[rows, plan.arm(time).astype(np.int64)] for plan in plans}",
        "                {plan.label: declared[rows, np.nan_to_num(data.treatment[:, time - 1], nan=0.0).astype(np.int64)] for plan in plans}",
        [
            f"{L}::test_a_wrong_outcome_regression_with_known_factors_recovers_the_truth",
            f"{L}::test_a_perturbed_node_moves_the_clever_covariate_from_that_node_on",
        ],
    ),
    "M8 censoring declaration dropped": (
        "src/cleverly/longitudinal/sequential.py",
        "            retention = np.nan_to_num(np.asarray(known.censoring_at(time), dtype=float), nan=1.0)\n            censoring.append",
        "            retention = np.ones(data.n)\n            censoring.append",
        [
            f"{L}::test_a_wrong_outcome_regression_with_known_factors_recovers_the_truth",
            f"{L}::test_a_known_censoring_factor_is_read",
        ],
    ),
    "M9 subset omits the carrier": (
        "src/cleverly/data/causal_data.py",
        "            known_treatment=(\n                None if self.known_treatment is None else self.known_treatment.subset(idx)\n            ),",
        "",
        [f"{P}::test_a_subset_and_a_bootstrap_replicate_carry_their_own_rows"],
    ),
    "M10 with_treatment keeps the declaration": (
        "src/cleverly/data/causal_data.py",
        "        known = (\n            self.known_treatment\n            if np.array_equal(a, np.asarray(self.treatment, dtype=float), equal_nan=True)\n            else None\n        )",
        "        known = self.known_treatment",
        [f"{P}::test_a_rewritten_treatment_drops_the_declaration"],
    ),
    "M11 incremental keeps the mechanism term": (
        "src/cleverly/inference/influence.py",
        "            0.0 if incremental.mechanism_known else derivative[:, index] * blip * treated_residual",
        "            derivative[:, index] * blip * treated_residual",
        [f"{P}::test_an_incremental_fit_on_a_known_mechanism_is_the_known_stochastic_regime"],
    ),
    "M12 identification check dropped": (
        "src/cleverly/longitudinal/sequential.py",
        "    _refuse_unidentified_regimens(data, plans)\n",
        "",
        [
            f"{L}::test_a_regimen_the_declared_design_cannot_follow_is_refused_before_any_learner",
            f"{L}::test_a_stochastic_policy_on_a_declared_zero_is_refused",
            f"{L}::test_a_declared_zero_retention_on_a_regimen_s_followers_is_refused",
        ],
    ),
    "M7c identification reads the observed arm": (
        "src/cleverly/longitudinal/sequential.py",
        "                    assigned = filled[rows, plan.arm(time).astype(np.int64)]",
        "                    assigned = filled[rows, np.nan_to_num(data.treatment[:, time - 1], nan=0.0).astype(np.int64)]",
        [f"{L}::test_a_regimen_the_declared_design_cannot_follow_is_refused_before_any_learner"],
    ),
    "M13 node MTP numerator ignores the declaration": (
        "src/cleverly/longitudinal/sequential.py",
        "                data, plans, time, at_risk, {plan.label: declared for plan in plans}, numerators",
        "                data, plans, time, at_risk, {plan.label: np.full_like(declared, 1.0 / declared.shape[1]) for plan in plans}, numerators",
        [
            f"{L}::test_a_modified_treatment_policy_at_a_declared_node_equals_a_learner_that_returns_it",
            f"{L}::test_a_held_declaration_equals_a_learner_that_returns_it",
        ],
    ),
    "M14 MTP ratio at another mechanism": (
        "src/cleverly/estimators/targeting.py",
        "        policies=None if nuisance.policies is None else nuisance.policies.design_at(propensity),",
        "        policies=None if nuisance.policies is None else nuisance.policies.design_at(None if propensity is None else np.full_like(propensity, 1.0 / propensity.shape[1])),",
        [f"{P}::test_a_discrete_modified_policy_on_a_known_mechanism_recovers_the_truth"],
    ),
    "M14b point MTP evaluated off the declaration (equivalent)": (
        "src/cleverly/estimators/_nuisance.py",
        "            # learns the ratio, and the preflight refuses it beside a declaration.\n            policy_set = PolicySet.evaluate(\n                tuple(policies), data, propensity=propensity.values,",
        "            # learns the ratio, and the preflight refuses it beside a declaration.\n            policy_set = PolicySet.evaluate(\n                tuple(policies), data, propensity=np.full_like(propensity.values, 1.0 / propensity.values.shape[1]),",
        [
            f"{P}::test_a_discrete_modified_policy_divides_by_the_known_mechanism",
            f"{P}::test_a_discrete_modified_policy_on_a_known_mechanism_recovers_the_truth",
        ],
    ),
    "M15 simulated confounding drops the declaration": (
        "src/cleverly/sensitivity/simulated_confounding.py",
        "            if result.data.known_treatment is not None and replacement.known_treatment is None:",
        "            if False:",
        [f"{P}::test_simulated_confounding_carries_the_flipped_mechanism_in_every_cell"],
    ),
    "M15b simulated confounding carries the unflipped mechanism": (
        "src/cleverly/sensitivity/simulated_confounding.py",
        "                    flipped_mechanism(result.data.known_treatment.values, treatment_strength)",
        "                    result.data.known_treatment.values",
        [f"{P}::test_simulated_confounding_carries_the_flipped_mechanism_in_every_cell"],
    ),
    "M16 fold support checks a declared node": (
        "src/cleverly/longitudinal/sequential.py",
        "            # A declared node fits no learner, so no training fold can lack a level there.\n            continue\n",
        "            pass\n",
        [f"{L}::test_a_rare_level_at_a_declared_node_needs_no_training_fold"],
    ),
    "M17 zero retention for a unit that stayed passes": (
        "src/cleverly/longitudinal/sequential.py",
        "            stayed = observed & data.uncensored[:, time - 1] & (np.nan_to_num(values) <= 0.0)",
        "            stayed = observed & data.uncensored[:, time - 1] & (np.nan_to_num(values) < 0.0)",
        [f"{L}::test_a_declared_zero_retention_for_a_unit_that_stayed_is_refused"],
    ),
    "M18 time-to-event declaration dropped": (
        "src/cleverly/longitudinal/data.py",
        "        if not known_columns:\n            return built\n",
        "        if True:\n            return built\n",
        [f"{L}::test_a_time_to_event_container_declares_its_baseline_mechanism"],
    ),
}

# M4: the mean-group curve divides by a uniform mechanism.  M5: the reduction spec drops the
# "Q" guard (equation 9) when the mechanism is known.  Both are written as whole-line edits.
EXTRA = {
    "M4 curve at another mechanism": [],
    "M5 no g fluctuation when known": [
        (
            "        return ReductionSpec(\n            refit=refit,",
            "        from ._nuisance import KnownPropensity as _K\n\n        return ReductionSpec(\n            refit=refit,",
        ),
        (
            "            guard=self.guard,\n            order=self.update_order,",
            "            guard=tuple(g for g in self.guard if not (g == 'Q' and isinstance(nuisance.propensity, _K))),\n            order=self.update_order,",
        ),
    ],
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def backup() -> dict[str, str]:
    BACKUP.mkdir(exist_ok=True)
    record = {}
    for spec in MUTATIONS.values():
        path = ROOT / spec[0]
        target = BACKUP / path.name
        shutil.copyfile(path, target)
        assert digest(target) == digest(path)
        record[spec[0]] = digest(path)
    (BACKUP / "sha256.json").write_text(json.dumps(record, indent=1))
    return record


def m4_edits(text: str) -> list[tuple[str, str]]:
    """Find the arm-mean curve's clever-covariate read and replace it by a uniform one."""
    old = "def arm_means("
    assert text.count(old) == 1
    return []


def run(name: str, record: dict[str, str]) -> dict[str, object]:
    spec = MUTATIONS[name]
    path = ROOT / spec[0]
    assert digest(path) == record[spec[0]], f"{name}: file differs from the backup before mutating"
    original = path.read_bytes()
    text = original.decode("utf-8")
    edits = EXTRA.get(name) if name in EXTRA else [(spec[1], spec[2])]
    if name == "M4 curve at another mechanism":
        edits = M4
    for old, new in edits:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))
    try:
        proc = subprocess.run(
            [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", *spec[3]],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
    finally:
        path.write_bytes(original)
    assert digest(path) == record[spec[0]], f"{name}: restore failed"
    tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else proc.stderr[-300:]
    failing = [line for line in proc.stdout.splitlines() if line.startswith("FAILED")]
    return {"mutation": name, "killed": proc.returncode != 0, "tail": tail, "failed": failing}


M4: list[tuple[str, str]] = [
    (
        "            out[arm] = ArmMean(psi, w * (submodel.column_for(arm) * residual + prediction - psi))",
        "            out[arm] = ArmMean(psi, w * (np.where(submodel.column_for(arm) != 0, 2.0, 0.0) * residual + prediction - psi))",
    )
]

if __name__ == "__main__":
    record = backup()
    names = sys.argv[1:] or list(MUTATIONS)
    results = [run(name, record) for name in names]
    for item in results:
        print(json.dumps(item))
    Path(__file__).with_name("_x15_mutations.json").write_text(json.dumps(results, indent=1))
