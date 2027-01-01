set -eu
cd tmle
ruff check src scripts tests/unit docs
ruff format --check src scripts tests/unit docs
mypy
CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit
python -m pytest -q --tb=short tests/unit/test_{hazard_msm,hazard_multinode,projection_basis_longitudinal}.py -k 'not under_a_rule and not ridge_on and not node_walked and not iterated'
python -m pytest -q --tb=short tests/unit/test_{recorded_before,hazard_walk_blocks,longitudinal_memory_guard*,longitudinal_mixed_node_sites,post_fit_assessment_battery,hazard_msm,projection_basis_longitudinal}.py -k 'not under_a_rule and not ridge_on and not iterated_mean and not node_walked and not rule_without and not weighted_score_parts and not curves_of_one and not reported_curves and not centred_cell and not rule_on_the_hazard and not solved_walk and not matrix_rebuilt and not sample_size_rule and not contributions_under'
