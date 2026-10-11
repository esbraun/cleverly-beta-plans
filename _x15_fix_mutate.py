from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x15_mutate.py")
lines = p.read_text(encoding="utf-8").split("\n")
# Lines 107..180 (1-based) hold the broken block and the closing brace of MUTATIONS.
start = 106
end = 180
assert lines[start].startswith('    "M12 identification check dropped"'), lines[start]
assert lines[end - 1] == "}", lines[end - 1]

block = r'''    "M12 identification check dropped": (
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
    "M14 point MTP ignores the declaration": (
        "src/cleverly/estimators/_nuisance.py",
        "            # learns the ratio, and the preflight refuses it beside a declaration.\n            policy_set = PolicySet.evaluate(\n                tuple(policies), data, propensity=propensity.values,",
        "            # learns the ratio, and the preflight refuses it beside a declaration.\n            policy_set = PolicySet.evaluate(\n                tuple(policies), data, propensity=np.full_like(propensity.values, 1.0 / propensity.values.shape[1]),",
        [f"{P}::test_a_discrete_modified_policy_divides_by_the_known_mechanism"],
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
}'''
lines = lines[:start] + block.split("\n") + lines[end:]
p.write_text("\n".join(lines), encoding="utf-8")
import ast

ast.parse(p.read_text(encoding="utf-8"))
print("ok")
